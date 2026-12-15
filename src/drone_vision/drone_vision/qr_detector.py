"""Detect QR codes in ROS camera images and publish RL-friendly image observations."""
import json


def normalized_box(points, image_width, image_height):
    """Convert QR corner points to pixel and center-normalized image coordinates."""
    corners = [(float(point[0]), float(point[1])) for point in points]
    xs, ys = zip(*corners)
    x0, x1 = max(0.0, min(xs)), min(float(image_width), max(xs))
    y0, y1 = max(0.0, min(ys)), min(float(image_height), max(ys))
    center_x, center_y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return {
        'center_px': [center_x, center_y],
        # Image center is (0, 0); right/down are positive, range is approximately [-1, 1].
        'center_norm': [2.0 * center_x / image_width - 1.0,
                        2.0 * center_y / image_height - 1.0],
        'size_norm': [(x1 - x0) / image_width, (y1 - y0) / image_height],
        'bbox_px': [x0, y0, x1 - x0, y1 - y0],
    }


def build_observation(stamp, frame_id, width, height, detections, target_payload=''):
    """Make a stable JSON observation; empty detections explicitly means target not seen."""
    visible = any((not target_payload or item['payload'] == target_payload)
                  for item in detections if item['payload'])
    return {
        'stamp': {'sec': int(stamp.sec), 'nanosec': int(stamp.nanosec)},
        'frame_id': frame_id,
        'image': {'width': int(width), 'height': int(height)},
        'target_payload': target_payload,
        'target_visible': visible,
        'detections': detections,
    }


def main(args=None):
    import cv2
    import rclpy
    from cv_bridge import CvBridge
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image
    from std_msgs.msg import String
    from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose, Point2D, Pose2D

    class QRDetector(Node):
        def __init__(self):
            super().__init__('qr_detector')
            self.image_topic = self.declare_parameter(
                'image_topic', '/X3/camera/image_raw').value
            self.target_payload = self.declare_parameter('target_payload', '').value
            self.publish_debug = self.declare_parameter('publish_annotated_image', True).value
            self.bridge = CvBridge()
            # Ubuntu OpenCV may lack QUIRC decoding. The WeChat QR implementation
            # bundled with opencv-contrib provides a working decoder on this system.
            self.wechat_detector = None
            if hasattr(cv2, 'wechat_qrcode_WeChatQRCode'):
                try:
                    self.wechat_detector = cv2.wechat_qrcode_WeChatQRCode()
                except cv2.error:
                    pass
            self.detector = None if self.wechat_detector else cv2.QRCodeDetector()
            self.observation_pub = self.create_publisher(String, '/X3/qr/observation', 10)
            self.data_pub = self.create_publisher(String, '/X3/qr/data', 10)
            self.detections_pub = self.create_publisher(Detection2DArray, '/X3/qr/detections', 10)
            self.debug_pub = self.create_publisher(Image, '/X3/qr/image_annotated', 2)
            self.subscription = self.create_subscription(
                Image, self.image_topic, self.on_image, qos_profile_sensor_data)
            self.get_logger().info(
                f'Listening to {self.image_topic}; target_payload={self.target_payload!r}; '
                f'decoder={"WeChat QR" if self.wechat_detector else "OpenCV QRCodeDetector"}')
            if not self.wechat_detector:
                self.get_logger().warning(
                    'Using OpenCV QRCodeDetector fallback; this OpenCV build must include QUIRC to decode QR payloads.')

        def decode(self, image):
            """Return decoded strings and corner arrays across OpenCV 4.x variants."""
            if self.wechat_detector:
                decoded, corners = self.wechat_detector.detectAndDecode(image)
                return list(decoded), list(corners) if corners is not None else []
            try:
                result = self.detector.detectAndDecodeMulti(image)
                if len(result) == 4:
                    found, decoded, corners, _ = result
                    if found and corners is not None:
                        return list(decoded), list(corners)
            except (cv2.error, TypeError, ValueError):
                pass
            payload, corners, _ = self.detector.detectAndDecode(image)
            return ([payload], [corners]) if corners is not None else ([], [])

        def on_image(self, msg):
            try:
                image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
                decoded, corners = self.decode(image)
            except Exception as exc:  # Keep this node alive if one malformed frame arrives.
                self.get_logger().warning(f'Could not process camera frame: {exc}')
                return

            height, width = image.shape[:2]
            array = Detection2DArray()
            array.header = msg.header
            feedback_items = []
            first_payload = ''
            for index, points in enumerate(corners):
                if points is None:
                    continue
                points = points.reshape(-1, 2)
                payload = decoded[index] if index < len(decoded) else ''
                box = normalized_box(points, width, height)
                feedback_items.append({
                    'payload': payload,
                    **box,
                    # OpenCV's detector does not expose calibrated confidence.
                    'confidence': 1.0 if payload else 0.0,
                })
                detection = Detection2D()
                detection.header = msg.header
                detection.id = payload if payload else f'undecoded_{index}'
                detection.bbox.center = Pose2D(
                    position=Point2D(x=box['center_px'][0], y=box['center_px'][1]), theta=0.0)
                detection.bbox.size_x = box['bbox_px'][2]
                detection.bbox.size_y = box['bbox_px'][3]
                result = ObjectHypothesisWithPose()
                result.hypothesis.class_id = payload if payload else 'qr_unreadable'
                result.hypothesis.score = 1.0 if payload else 0.0
                detection.results.append(result)
                array.detections.append(detection)

                if payload and (not self.target_payload or payload == self.target_payload):
                    first_payload = first_payload or payload
                color = (0, 220, 0) if payload else (0, 165, 255)
                cv2.polylines(image, [points.astype('int32')], True, color, 2)
                label = payload if payload else 'QR undecoded'
                cv2.putText(image, label[:48], tuple(points[0].astype('int32')),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)

            observation = build_observation(
                msg.header.stamp, msg.header.frame_id, width, height,
                feedback_items, self.target_payload)
            out = String()
            out.data = json.dumps(observation, separators=(',', ':'), allow_nan=False)
            self.observation_pub.publish(out)
            data = String()
            data.data = first_payload
            self.data_pub.publish(data)
            self.detections_pub.publish(array)
            if self.publish_debug:
                self.debug_pub.publish(self.bridge.cv2_to_imgmsg(image, encoding='bgr8'))

    rclpy.init(args=args)
    node = QRDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
