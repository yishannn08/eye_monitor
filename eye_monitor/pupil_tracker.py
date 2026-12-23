import cv2
import numpy as np


def fit_pupil_ellipse(gray, threshold=40, min_area=50):
    """Detect the darkest pupil contour and return (cx, cy, radius)."""
    if gray is None or gray.size == 0:
        return None

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(blurred, threshold, 255, cv2.THRESH_BINARY_INV)

    contours, _ = cv2.findContours(
        binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    if not contours:
        return None

    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < min_area:
        return None

    if len(largest) >= 5:
        (cx, cy), (major, minor), _ = cv2.fitEllipse(largest)
        radius = float((major + minor) / 4.0)
    else:
        (cx, cy), radius = cv2.minEnclosingCircle(largest)
        radius = float(radius)

    return float(cx), float(cy), radius


def evaluate_plr(radius, baseline_radius, constriction_ratio=0.15):
    """Evaluate Pupillary Light Reflex (PLR) status and relative change."""
    if radius is None:
        return 'NO_PUPIL', 0.0
    if baseline_radius is None or baseline_radius <= 0:
        return 'CALIBRATING', 0.0

    change = (radius - baseline_radius) / baseline_radius
    if change <= -constriction_ratio:
        return 'CONSTRICTED', float(change)
    return 'NORMAL', float(change)
