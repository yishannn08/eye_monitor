
import cv2
import numpy as np
import mediapipe as mp

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String


LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]


class EyeCameraNode(Node):

    def __init__(self):
        super().__init__('eye_camera')

        self.publisher = self.create_publisher(
            Bool, '/eye/blink', 10
        )
        self.status_publisher = self.create_publisher(
            String, '/eye/camera_status', 10
        )

        self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
        self.cap.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*'MJPG')
        )
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path='/home/momoko/ros2_ws/models/face_landmarker.task'
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_faces=1
        )

        self.detector = mp.tasks.vision.FaceLandmarker.create_from_options(
            options
        )

        self.frame_count = 0
        self.threshold = 0.21
        self.min_blink_frames = 2

        self.left_state = 'OPEN'
        self.right_state = 'OPEN'

        self.left_blinks = 0
        self.right_blinks = 0
        self.last_total = 0

        self.left_start = None
        self.right_start = None

        self.left_duration = 0
        self.right_duration = 0

        self.blink_sent = False

        self.timer = self.create_timer(0.03, self.camera_callback)

        self.get_logger().info('Eye Camera Node started')

    def distance(self, p1, p2):
        return np.linalg.norm(np.array(p1) - np.array(p2))

    def get_eye_points(self, landmarks, indices, width, height):
        points = []

        for index in indices:
            x = int(landmarks[index].x * width)
            y = int(landmarks[index].y * height)
            points.append((x, y))

        return points

    def calculate_ear(self, points):
        p1, p2, p3, p4, p5, p6 = points

        v1 = self.distance(p2, p6)
        v2 = self.distance(p3, p5)
        h = self.distance(p1, p4)

        if h == 0:
            return 0.0

        return (v1 + v2) / (2.0 * h)

    def update_eye(self, eye, ear, frame):
        if eye == 'LEFT':
            previous = self.left_state

            if ear < self.threshold:
                self.left_state = 'CLOSED'
            else:
                self.left_state = 'OPEN'

            if previous == 'OPEN' and self.left_state == 'CLOSED':
                self.left_start = frame

            if previous == 'CLOSED' and self.left_state == 'OPEN':
                if self.left_start is not None:
                    duration = frame - self.left_start

                    if duration >= self.min_blink_frames:
                        self.left_blinks += 1
                        self.left_duration = duration / 30.0

                self.left_start = None

        else:
            previous = self.right_state

            if ear < self.threshold:
                self.right_state = 'CLOSED'
            else:
                self.right_state = 'OPEN'

            if previous == 'OPEN' and self.right_state == 'CLOSED':
                self.right_start = frame

            if previous == 'CLOSED' and self.right_state == 'OPEN':
                if self.right_start is not None:
                    duration = frame - self.right_start

                    if duration >= self.min_blink_frames:
                        self.right_blinks += 1
                        self.right_duration = duration / 30.0

                self.right_start = None

    def camera_callback(self):
        ret, frame = self.cap.read()

        if not ret:
            return

        self.frame_count += 1

        height, width = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = int(self.frame_count * 33.3)

        result = self.detector.detect_for_video(mp_image, timestamp)

        if result.face_landmarks:
            landmarks = result.face_landmarks[0]

            left_points = self.get_eye_points(
                landmarks, LEFT_EYE, width, height
            )
            right_points = self.get_eye_points(
                landmarks, RIGHT_EYE, width, height
            )

            left_ear = self.calculate_ear(left_points)
            right_ear = self.calculate_ear(right_points)

            self.update_eye('LEFT', left_ear, self.frame_count)
            self.update_eye('RIGHT', right_ear, self.frame_count)

            cv2.polylines(
                frame, [np.array(left_points)],
                True, (0, 255, 0), 1
            )
            cv2.polylines(
                frame, [np.array(right_points)],
                True, (0, 255, 0), 1
            )

            cv2.putText(
                frame,
                f'LEFT: {self.left_state} EAR: {left_ear:.2f}',
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 0), 2
            )

            cv2.putText(
                frame,
                f'RIGHT: {self.right_state} EAR: {right_ear:.2f}',
                (10, 60), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 0), 2
            )

            cv2.putText(
                frame,
                f'Left Blinks: {self.left_blinks}',
                (10, 90), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 2
            )

            cv2.putText(
                frame,
                f'Right Blinks: {self.right_blinks}',
                (10, 120), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 2
            )

            total_blinks = self.left_blinks + self.right_blinks

            if total_blinks > self.last_total:
               msg = Bool()
               msg.data = True
               self.publisher.publish(msg)
               self.last_total = total_blinks

            if total_blinks > self.last_total:
                self.publisher.publish(msg)
                self.last_total = total_blinks

            status = String()
            status.data = (
                f'Left: {self.left_state}, '
                f'Right: {self.right_state}, '
                f'Blinks: {total_blinks}'
            )
            self.status_publisher.publish(status)

        else:
            cv2.putText(
                frame, 'FACE NOT DETECTED',
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 0, 255), 2
            )

        cv2.imshow('Eye Monitor', frame)
        cv2.waitKey(1)

    def destroy_node(self):
        self.cap.release()
        self.detector.close()
        cv2.destroyAllWindows()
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
