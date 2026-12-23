 import math

import cv2
from cv_bridge import CvBridge
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class EyeCameraNode(Node):

    def __init__(self):
        super().__init__('eye_camera_node')
        self.declare_parameter('source', 'sim')
        self.declare_parameter('fps', 30.0)

        self.source = str(self.get_parameter('source').value)
        fps = float(self.get_parameter('fps').value)
        if fps <= 0.0:
            fps = 30.0

        self.pub = self.create_publisher(Image, '/eye/image_raw', 10)
        self.bridge = CvBridge()
        self.cap = None
        self.frame_count = 0

        if self.source != 'sim':
            src = int(self.source) if self.source.isdigit() else self.source
            self.cap = cv2.VideoCapture(src)
            if not self.cap.isOpened():
                self.get_logger().warning(
                    f'Failed to open {self.source}, falling back to sim'
                )
                self.cap = None
                self.source = 'sim'

        self.timer = self.create_timer(1.0 / fps, self.timer_callback)

    def _make_sim_frame(self):
        frame = np.full((240, 320), 200, dtype=np.uint8)
        cx, cy = 160, 120
        # 周期性收缩再恢复，模拟 PLR 对光反射
        phase = self.frame_count % 120
        if 40 <= phase < 80:
            t = (phase - 40) / 40.0
            radius = int(40 - 16 * math.sin(math.pi * t))
        else:
            radius = 40
        cv2.circle(frame, (cx, cy), radius, 10, -1)
        return frame

    def timer_callback(self):
        if self.cap is not None:
            ret, frame = self.cap.read()
            if not ret:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                return
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = self._make_sim_frame()

        msg = self.bridge.cv2_to_imgmsg(gray, encoding='mono8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'eye_camera'
        self.pub.publish(msg)
        self.frame_count += 1

    def destroy_node(self):
        if self.cap is not None:
            self.cap.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = EyeCameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
