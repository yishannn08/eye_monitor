import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class EyeCameraNode(Node):

    def __init__(self):
        super().__init__('eye_camera_node')
        self.declare_parameter('camera_index', 0)
        self.declare_parameter('fps', 30.0)

        camera_index = int(self.get_parameter('camera_index').value)
        fps = float(self.get_parameter('fps').value)

        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            self.get_logger().error(
                f'Failed to open camera index {camera_index}'
            )
            raise RuntimeError('Camera open failed')

        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, '/eye/image_raw', 10)
        self.timer = self.create_timer(1.0 / fps, self.timer_callback)
        self.get_logger().info(
            f'Started camera index {camera_index} at {fps} FPS'
        )

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().warning('Failed to grab frame from camera')
            return

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        msg = self.bridge.cv2_to_imgmsg(gray, encoding='mono8')
        msg.header.stamp = self.get_clock().now().to_msg()
        self.pub.publish(msg)

    def destroy_node(self):
        if hasattr(self, 'cap') and self.cap.isOpened():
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
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
