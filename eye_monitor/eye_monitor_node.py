# SPDX-FileCopyrightText: 2026 CHAI YI SHAN
# SPDX-License-Identifier: BSD-3-Clause

import csv
from datetime import datetime
import os
import time

from cv_bridge import CvBridge
from eye_monitor.pupil_tracker import PupilTracker
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image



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

        log_dir = os.path.expanduser('~/ros2_ws/src/eye_monitor/eye_logs')
        os.makedirs(log_dir, exist_ok=True)
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.csv_path = os.path.join(log_dir, f'plr_{stamp}.csv')
        self.csv_file = open(self.csv_path, mode='w', newline='')
        self.csv_writer = csv.writer(self.csv_file)
        self.csv_writer.writerow([
            'timestamp', 'elapsed_s',
            'l_radius_px', 'l_change_pct', 'l_status',
            'r_radius_px', 'r_change_pct', 'r_status'
        ])
        self.start_time = time.time()

        self.get_logger().info(f'EyeMonitorNode started. Saving CSV to: {self.csv_path}')

    def image_callback(self, msg):
        gray = self.bridge.imgmsg_to_cv2(msg, desired_encoding='mono8')
        r_left, r_right, debug_frame = self.tracker.detect_pupils(gray)

        s_left, c_left = self.tracker.update_and_evaluate('L', r_left)
        s_right, c_right = self.tracker.update_and_evaluate('R', r_right)

        now = time.time()
        elapsed = now - self.start_time
        self.csv_writer.writerow([
            f'{now:.3f}',
            f'{elapsed:.2f}',
            f'{r_left:.2f}' if r_left is not None else '',
            f'{c_left * 100:.2f}' if r_left is not None else '',
            s_left,
            f'{r_right:.2f}' if r_right is not None else '',
            f'{c_right * 100:.2f}' if r_right is not None else '',
            s_right,
        ])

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

    def destroy_node(self):
        if hasattr(self, 'csv_file') and not self.csv_file.closed:
            self.csv_file.close()
        super().destroy_node()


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
