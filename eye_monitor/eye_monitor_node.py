from cv_bridge import CvBridge
from eye_monitor.pupil_tracker import evaluate_plr, fit_pupil_ellipse
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32, String


class EyeMonitorNode(Node):

    def __init__(self):
        super().__init__('eye_monitor_node')
        self.declare_parameter('threshold', 40)
        self.declare_parameter('baseline_frames', 30)
        self.declare_parameter('constriction_ratio', 0.15)

        self.threshold = int(self.get_parameter('threshold').value)
        self.baseline_frames = int(self.get_parameter('baseline_frames').value)
        self.constriction_ratio = float(
            self.get_parameter('constriction_ratio').value
        )

        self.bridge = CvBridge()
        self.baseline_samples = []
        self.baseline_radius = None
        self.last_status = None

        self.radius_pub = self.create_publisher(Float32, '/eye/pupil_radius', 10)
        self.status_pub = self.create_publisher(String, '/eye/plr_status', 10)
        self.sub = self.create_subscription(
            Image, '/eye/image_raw', self.image_callback, 10
        )

    def image_callback(self, msg):
        gray = self.bridge.imgmsg_to_cv2(msg, desired_encoding='mono8')
        result = fit_pupil_ellipse(gray, threshold=self.threshold)
        radius = result[2] if result is not None else None

        if radius is not None and self.baseline_radius is None:
            self.baseline_samples.append(radius)
            if len(self.baseline_samples) >= self.baseline_frames:
                self.baseline_radius = sum(self.baseline_samples) / len(
                    self.baseline_samples
                )
                self.get_logger().info(
                    f'Baseline pupil radius set: {self.baseline_radius:.2f} px'
                )

        status, change = evaluate_plr(
            radius,
            self.baseline_radius,
            constriction_ratio=self.constriction_ratio,
        )

        radius_msg = Float32()
        radius_msg.data = float(radius) if radius is not None else -1.0
        self.radius_pub.publish(radius_msg)

        status_msg = String()
        status_msg.data = status
        self.status_pub.publish(status_msg)

        if status != self.last_status:
            self.get_logger().info(
                f'PLR status: {status} (change={change:+.2%})'
            )
            self.last_status = status


def main(args=None):
    rclpy.init(args=args)
    node = EyeMonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
