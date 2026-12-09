import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Int32, String


class EyeMonitorNode(Node):
    """Monitor blink events and publish blink count and eye status."""

    def __init__(self) -> None:
        super().__init__('eye_monitor')
        self.declare_parameter('low_blink_threshold', 5)
        self._threshold = int(
            self.get_parameter('low_blink_threshold').value
        )
        self._blink_count = 0

        self._blink_sub = self.create_subscription(
            Bool,
            '/eye/blink',
            self._on_blink,
            10,
        )
        self._count_pub = self.create_publisher(Int32, '/eye/blink_count', 10)
        self._status_pub = self.create_publisher(String, '/eye/status', 10)

        self._publish_status()
        self.get_logger().info('EyeMonitorNode started.')

    def record_blink(self, blinked: bool) -> int:
        """Update blink count if blinked is True and return current count."""
        if blinked:
            self._blink_count += 1
        return self._blink_count

    def evaluate_status(self) -> str:
        """Return a simple status message based on current blink count."""
        if self._blink_count < self._threshold:
            return f'low_blink ({self._blink_count})'
        return f'normal ({self._blink_count})'

    def _publish_status(self) -> None:
        count_msg = Int32()
        count_msg.data = self._blink_count
        self._count_pub.publish(count_msg)

        status_msg = String()
        status_msg.data = self.evaluate_status()
        self._status_pub.publish(status_msg)

    def _on_blink(self, msg: Bool) -> None:
        if msg.data:
            self.record_blink(True)
            self.get_logger().info(f'Blink detected! Total: {self._blink_count}')
        self._publish_status()


def main(args=None) -> None:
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
