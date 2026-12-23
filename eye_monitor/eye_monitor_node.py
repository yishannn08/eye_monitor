import time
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
        self.last_log_time = 0.0
        self.log_interval = 0.5
        self.get_logger().info('EyeMonitorNode (dual eye box) started.')

    def image_callback(self, msg):
        gray = self.bridge.imgmsg_to_cv2(msg, desired_encoding='mono8')
        r_left, r_right, debug_frame = self.tracker.detect_pupils(gray)

        s_left, c_left = self.tracker.update_and_evaluate('L', r_left)
        s_right, c_right = self.tracker.update_and_evaluate('R', r_right)

        now = time.time()
        if now - self.last_log_time >= self.log_interval:
            self.last_log_time = now
            l_str = (
                f'{s_left} (r={r_left:.1f}px, {c_left*100:+.1f}%)'
                if r_left is not None else 'NO_EYE'
            )
            r_str = (
                f'{s_right} (r={r_right:.1f}px, {c_right*100:+.1f}%)'
                if r_right is not None else 'NO_EYE'
            )
            self.get_logger().info(f'L: {l_str} | R: {r_str}')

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

