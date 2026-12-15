#include <gazebo/gazebo.hh>
#include <gazebo/physics/physics.hh>
#include <gazebo_ros/node.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <std_msgs/msg/bool.hpp>
#include <algorithm>
#include <mutex>

namespace gazebo {
class PracticeVelocity : public ModelPlugin {
  using Twist = geometry_msgs::msg::Twist;
  using Bool = std_msgs::msg::Bool;
  using Odom = nav_msgs::msg::Odometry;
  using Vec = ignition::math::Vector3d;
  physics::LinkPtr link;
  gazebo_ros::Node::SharedPtr node;
  rclcpp::Subscription<Twist>::SharedPtr twist;
  rclcpp::Subscription<Bool>::SharedPtr enable;
  rclcpp::Publisher<Odom>::SharedPtr odom;
  std::mutex guard;
  Twist goal;
  bool enabled = true, fresh = false;
  double received = -10, sent = -1;
  event::ConnectionPtr update;

 public:
  void Load(physics::ModelPtr model, sdf::ElementPtr sdf) override {
    link = model->GetLink("base_link");
    node = gazebo_ros::Node::Get(sdf);
    twist = node->create_subscription<Twist>("/X3/gazebo/command/twist", 1,
      [this](Twist::SharedPtr m) {
        std::lock_guard<std::mutex> lock(guard);
        goal = *m;
        fresh = true;
      });
    enable = node->create_subscription<Bool>("/X3/enable", 1,
      [this](Bool::SharedPtr m) {
        std::lock_guard<std::mutex> lock(guard);
        enabled = m->data;
        goal = Twist();
      });
    odom = node->create_publisher<Odom>("/model/x3/odometry", 5);
    update = event::Events::ConnectWorldUpdateBegin(
      [this](const common::UpdateInfo &info) { step(info.simTime); });
  }

  void step(const common::Time &stamp) {
    const double t = stamp.Double();
    auto pose = link->WorldPose();
    auto rot = pose.Rot();
    auto vel = link->WorldLinearVel();
    auto rate = link->WorldAngularVel();
    Twist cmd;
    bool active;
    {
      std::lock_guard<std::mutex> lock(guard);
      if (fresh) { received = t; fresh = false; }
      active = enabled;
      if (t >= received && t-received < 0.5) cmd = goal;
    }
    if (active) {
      // Ideal 1 kg vehicle. Direct world forces, no rotor model.
      auto bound = [](double x){return std::clamp(x,-1.,1.);};
      Vec desired(bound(cmd.linear.x),bound(cmd.linear.y),bound(cmd.linear.z));
      Vec force = (rot.RotateVector(desired)-vel)*5.0;
      force.Z() += 9.81;
      link->AddForce(force);
      link->AddTorque(Vec(-0.4*rot.Roll()-0.14*rate.X(),
                          -0.4*rot.Pitch()-0.14*rate.Y(),
                          0.16*(bound(cmd.angular.z)-rate.Z())));
    }
    if (t >= sent && t-sent < .019999) return;
    sent = t;
    Odom m;
    m.header.stamp.sec = stamp.sec;
    m.header.stamp.nanosec = stamp.nsec;
    m.header.frame_id = "world";
    m.child_frame_id = "base_link";
    auto &p = m.pose.pose.position;
    p.x = pose.Pos().X(); p.y = pose.Pos().Y(); p.z = pose.Pos().Z();
    auto &q = m.pose.pose.orientation;
    q.x = rot.X(); q.y = rot.Y(); q.z = rot.Z(); q.w = rot.W();
    auto v = rot.RotateVectorReverse(vel);
    auto w = rot.RotateVectorReverse(rate);
    auto &u = m.twist.twist;
    u.linear.x = v.X(); u.linear.y = v.Y(); u.linear.z = v.Z();
    u.angular.x = w.X(); u.angular.y = w.Y(); u.angular.z = w.Z();
    odom->publish(m);
  }
};
GZ_REGISTER_MODEL_PLUGIN(PracticeVelocity)
}
