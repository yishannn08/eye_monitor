import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from eye_monitor.pupil_tracker import PupilTracker


class EyeMonitorNode(Node):

    def __init__(self):
        super().__init__('eye_monitor_node')
        self.bridge = CvBridge()
        self.tracker = PupilTracker(calibration_frames=30, constriction_threshold=-0.15)
        self.sub = self.create_subscription(
            Image, '/eye/image_raw', self.image_callback, 10
        )
        self.debug_pub = self.create_publisher(Image, '/eye/debug_image', 10)
        self.get_logger().info('EyeMonitorNode with center guide box started.')

    def image_callback(self, msg):
        gray = self.bridge.imgmsg_to_cv2(msg, desired_encoding='mono8')
        radius, center, debug_frame = self.tracker.detect_pupil(gray)
        status, change = self.tracker.update_and_evaluate(radius)

        if status == 'CALIBRATED':
            self.get_logger().info(
                f'Baseline pupil radius set: {self.tracker.baseline_radius:.2f} px'
            )
        elif status in ('NORMAL', 'CONSTRICTED'):
            self.get_logger().info(
                f'PLR status: {status} (radius={radius:.2f}px, change={change*100:+.2f}%)'
            )

        debug_msg = self.bridge.cv2_to_imgmsg(debug_frame, encoding='bgr8')
        debug_msg.header = msg.header
        self.debug_pub.publish(debug_msg)


def main(args=None):
    rclpy.init(args=args)
    node = EyeMonitorNode()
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
