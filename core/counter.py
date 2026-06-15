"""OpenCV-based pipeline for detecting and counting cigarette filters."""

import cv2
import numpy as np

RESIZE_MAX_WIDTH = 2000


def preprocess_image(image_path: str) -> tuple[np.ndarray, np.ndarray] | tuple[None, None]:
    """Load and preprocess an image for circle detection.

    Args:
        image_path: Path to the input image (JPG/PNG).

    Returns:
        A tuple (original_bgr, preprocessed_gray), or (None, None) if the
        image could not be read.
    """
    original = cv2.imread(image_path)
    if original is None:
        return None, None

    height, width = original.shape[:2]
    if width > RESIZE_MAX_WIDTH:
        scale = RESIZE_MAX_WIDTH / width
        original = cv2.resize(original, (RESIZE_MAX_WIDTH, int(height * scale)))

    gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    blurred = cv2.GaussianBlur(enhanced, (9, 9), 2)

    return original, blurred


def _watershed_segments(preprocessed: np.ndarray, original: np.ndarray, threshold_flag: int) -> tuple[int, np.ndarray]:
    """Run one watershed pass using the given Otsu threshold polarity.

    Args:
        preprocessed: Grayscale, blurred image from preprocess_image().
        original: Original BGR image, used as input to cv2.watershed.
        threshold_flag: cv2.THRESH_BINARY or cv2.THRESH_BINARY_INV.

    Returns:
        A tuple (count, markers) where markers is the watershed label image.
    """
    _, thresh = cv2.threshold(preprocessed, 0, 255, threshold_flag + cv2.THRESH_OTSU)

    kernel = np.ones((3, 3), np.uint8)
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)

    sure_bg = cv2.dilate(opening, kernel, iterations=3)

    distance = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    _, sure_fg = cv2.threshold(distance, 0.3 * distance.max(), 255, 0)
    sure_fg = sure_fg.astype(np.uint8)

    unknown = cv2.subtract(sure_bg, sure_fg)

    _, markers = cv2.connectedComponents(sure_fg)
    markers = markers + 1
    markers[unknown == 255] = 0

    markers = cv2.watershed(original.copy(), markers)

    count = max(len(np.unique(markers)) - 2, 0)
    return count, markers


def detect_watershed(preprocessed: np.ndarray, original: np.ndarray, params: dict) -> tuple[int, np.ndarray]:
    """Count circles using watershed segmentation.

    Best for touching/packed circles (cigarette filter use case). Since
    photos may show light filters on a dark background or dark filters on a
    light background, both Otsu threshold polarities are tried and the one
    that yields more separated regions is kept.

    Args:
        preprocessed: Grayscale, blurred image from preprocess_image().
        original: Original BGR image, used as input to cv2.watershed.
        params: Detection parameters (unused by this algorithm, accepted for
            a uniform interface with detect_hough).

    Returns:
        A tuple (count, markers) where markers is the watershed label image.
    """
    count_binary, markers_binary = _watershed_segments(preprocessed, original, cv2.THRESH_BINARY)
    count_inverted, markers_inverted = _watershed_segments(preprocessed, original, cv2.THRESH_BINARY_INV)

    if count_binary >= count_inverted:
        return count_binary, markers_binary
    return count_inverted, markers_inverted


def detect_hough(preprocessed: np.ndarray, params: dict) -> tuple[int, np.ndarray]:
    """Count circles using the Hough Circle Transform.

    Fallback algorithm, works better when circles are separated.

    Args:
        preprocessed: Grayscale, blurred image from preprocess_image().
        params: Detection parameters with keys "min_radius", "max_radius"
            and "min_distance".

    Returns:
        A tuple (count, circles) where circles is an array of shape (n, 3)
        with columns (x, y, radius), empty if none were found.
    """
    circles = cv2.HoughCircles(
        preprocessed,
        cv2.HOUGH_GRADIENT,
        dp=1,
        minDist=params["min_distance"],
        param1=50,
        param2=30,
        minRadius=params["min_radius"],
        maxRadius=params["max_radius"],
    )

    if circles is None:
        return 0, np.empty((0, 3))

    circles = circles[0]
    return len(circles), circles


def draw_overlay(original: np.ndarray, detection_result: np.ndarray, count: int, algorithm: str) -> np.ndarray:
    """Draw detection results and the count on top of the original image.

    Args:
        original: Original BGR image.
        detection_result: Watershed markers (for "watershed") or an array of
            (x, y, radius) circles (for "hough").
        count: Number of filters detected.
        algorithm: Either "watershed" or "hough".

    Returns:
        A copy of the original image annotated with the detection results
        and the count.
    """
    overlay = original.copy()

    if algorithm == "watershed":
        overlay[detection_result == -1] = [0, 255, 0]
    else:
        for x, y, radius in detection_result:
            cv2.circle(overlay, (int(x), int(y)), int(radius), (0, 255, 0), 2)

    cv2.rectangle(overlay, (10, 10), (220, 70), (0, 0, 0), -1)
    cv2.putText(
        overlay,
        f"Jumlah: {count}",
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (0, 255, 0),
        2,
    )

    return overlay


def count_filters(image_path: str, params: dict) -> dict:
    """Detect and count cigarette filters in an image.

    Args:
        image_path: Path to the input image (JPG/PNG).
        params: Detection parameters:
            "min_radius": minimum expected circle radius in pixels.
            "max_radius": maximum expected circle radius in pixels.
            "min_distance": minimum distance between detected circle centers.
            "algorithm": either "watershed" or "hough".

    Returns:
        A dictionary with keys:
            "success": bool, whether detection completed without error.
            "count": int, number of filters detected.
            "original": numpy array (BGR), the (possibly resized) input image, or None on error.
            "overlay": numpy array (BGR) with detections drawn, or None on error.
            "error": str or None, error message if detection failed.
    """
    original, preprocessed = preprocess_image(image_path)
    if original is None:
        return {
            "success": False,
            "count": 0,
            "original": None,
            "overlay": None,
            "error": f"Failed to read image: {image_path}",
        }

    try:
        if params["algorithm"] == "hough":
            count, detection_result = detect_hough(preprocessed, params)
        else:
            count, detection_result = detect_watershed(preprocessed, original, params)

        overlay = draw_overlay(original, detection_result, count, params["algorithm"])

        return {
            "success": True,
            "count": count,
            "original": original,
            "overlay": overlay,
            "error": None,
        }
    except Exception as exc:
        return {
            "success": False,
            "count": 0,
            "original": None,
            "overlay": None,
            "error": str(exc),
        }
