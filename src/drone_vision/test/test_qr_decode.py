from pathlib import Path

import cv2
import pytest


def test_bundled_training_marker_is_decodable():
    if not hasattr(cv2, 'wechat_qrcode_WeChatQRCode'):
        pytest.skip('OpenCV WeChat QR decoder is not available in this OpenCV build')
    image = cv2.imread(str(Path(__file__).parent / 'data' / 'qr_target.png'))
    decoder = cv2.wechat_qrcode_WeChatQRCode()
    decoded, corners = decoder.detectAndDecode(image)
    assert 'X3-TARGET-001' in decoded
    assert corners is not None
