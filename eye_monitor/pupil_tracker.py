import cv2
import numpy as np


class PupilTracker:

    def __init__(self, calibration_frames=30, constriction_threshold=-0.15):
        self.calibration_frames = calibration_frames
        self.constriction_threshold = constriction_threshold
        self.baseline_samples = []
        self.baseline_radius = None

    def detect_pupil(self, gray_frame):
        h, w = gray_frame.shape[:2]
        debug_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGR)

        box_w, box_h = 180, 120
        x1 = (w - box_w) // 2
        y1 = (h - box_h) // 2
        x2 = x1 + box_w
        y2 = y1 + box_h

        roi = gray_frame[y1:y2, x1:x2]

        blurred = cv2.GaussianBlur(roi, (7, 7), 0)
        min_val = int(np.min(blurred))
        _, thresh = cv2.threshold(
            blurred, min_val + 25, 255, cv2.THRESH_BINARY_INV
        )
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        best_radius = None
        best_center = None
        box_color = (0, 255, 255)
        hint_text = 'Put your eye in the box'

        if contours:
            largest = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest)
            if len(largest) >= 5 and 30 < area < (box_w * box_h * 0.4):
                ellipse = cv2.fitEllipse(largest)
                (cx, cy), (axis_a, axis_b), _ = ellipse
                best_radius = (axis_a + axis_b) / 4.0
                best_center = (int(x1 + cx), int(y1 + cy))

                cv2.circle(debug_frame, best_center, int(best_radius), (0, 0, 255), 2)
                cv2.circle(debug_frame, best_center, 2, (0, 255, 0), -1)

                box_color = (0, 255, 0)
                hint_text = f'LOCKED: r={best_radius:.1f}px'

        cv2.rectangle(debug_frame, (x1, y1), (x2, y2), box_color, 2)
        cv2.putText(
            debug_frame,
            hint_text,
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            box_color,
            2,
        )

        return best_radius, best_center, debug_frame

    def update_and_evaluate(self, radius_px):
        if radius_px is None:
            return 'NO_EYE_DETECTED', 0.0

        if self.baseline_radius is None:
            self.baseline_samples.append(radius_px)
            if len(self.baseline_samples) >= self.calibration_frames:
                self.baseline_radius = float(np.median(self.baseline_samples))
                return 'CALIBRATED', 0.0
            return 'CALIBRATING', 0.0

        change = (radius_px - self.baseline_radius) / self.baseline_radius
        if change <= self.constriction_threshold:
            return 'CONSTRICTED', change
        return 'NORMAL', change

