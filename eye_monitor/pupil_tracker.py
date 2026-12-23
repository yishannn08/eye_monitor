# SPDX-FileCopyrightText: 2026 CHAI YI SHAN
# SPDX-License-Identifier: BSD-3-Clause

from collections import deque

import cv2
import numpy as np


class PupilTracker:

    def __init__(self, calibration_frames=30, constriction_threshold=-0.15, smooth_window=5):
        self.calibration_frames = calibration_frames
        self.constriction_threshold = constriction_threshold
        self.baseline_samples = {'L': [], 'R': []}
        self.baseline_radius = {'L': None, 'R': None}
        self.history = {
            'L': deque(maxlen=smooth_window),
            'R': deque(maxlen=smooth_window),
        }

    def _detect_in_box(self, gray_frame, debug_frame, x1, y1, x2, y2, label):
        box_w = x2 - x1
        box_h = y2 - y1
        roi = gray_frame[y1:y2, x1:x2]

        blurred = cv2.GaussianBlur(roi, (7, 7), 0)
        min_val = int(np.min(blurred))
        _, thresh = cv2.threshold(
            blurred, min_val + 30, 255, cv2.THRESH_BINARY_INV
        )
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        radius = None
        box_color = (0, 255, 255)
        hint_text = f'{label}: align eye'

        if contours:
            largest = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest)
            if len(largest) >= 5 and 25 < area < (box_w * box_h * 0.45):
                ellipse = cv2.fitEllipse(largest)
                (cx, cy), (axis_a, axis_b), _ = ellipse
                r_candidate = (axis_a + axis_b) / 4.0
                if 5.0 < r_candidate < 24.0:
                    radius = r_candidate
                    center = (int(x1 + cx), int(y1 + cy))
                    cv2.circle(debug_frame, center, int(radius), (0, 0, 255), 2)
                    cv2.circle(debug_frame, center, 2, (0, 255, 0), -1)
                    box_color = (0, 255, 0)
                    hint_text = f'{label}: {radius:.1f}px'

        cv2.rectangle(debug_frame, (x1, y1), (x2, y2), box_color, 2)
        cv2.putText(
            debug_frame,
            hint_text,
            (x1, y1 - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            box_color,
            2,
        )
        return radius

    def detect_pupils(self, gray_frame):
        h, w = gray_frame.shape[:2]
        debug_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGR)

        box_w, box_h = 90, 65
        gap = 50
        cy = h // 2
        y1 = cy - box_h // 2
        y2 = cy + box_h // 2

        lx1 = w // 2 - gap // 2 - box_w
        lx2 = lx1 + box_w
        rx1 = w // 2 + gap // 2
        rx2 = rx1 + box_w

        r_left = self._detect_in_box(gray_frame, debug_frame, lx1, y1, lx2, y2, 'L')
        r_right = self._detect_in_box(gray_frame, debug_frame, rx1, y1, rx2, y2, 'R')

        return r_left, r_right, debug_frame

    def update_and_evaluate(self, side, radius_px):
        if radius_px is None:
            return 'NO_EYE', 0.0

        self.history[side].append(radius_px)
        smooth_r = float(np.mean(self.history[side]))

        if self.baseline_radius[side] is None:
            if smooth_r >= 12.0:
                self.baseline_samples[side].append(smooth_r)
            if len(self.baseline_samples[side]) >= self.calibration_frames:
                self.baseline_radius[side] = float(
                    np.median(self.baseline_samples[side])
                )
                return 'CALIBRATED', 0.0
            return 'CALIBRATING', 0.0

        change = (smooth_r - self.baseline_radius[side]) / self.baseline_radius[side]
        if change <= self.constriction_threshold:
            return 'CONSTRICTED', change
        return 'NORMAL', change
