"""Unit tests for core.counter OpenCV detection."""

import os
import tempfile
import unittest

import cv2
import numpy as np

from core.counter import count_filters

SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "samples")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")

DEFAULT_PARAMS = {
    "min_radius": 20,
    "max_radius": 80,
    "min_distance": 30,
    "algorithm": "watershed",
}


class TestCounter(unittest.TestCase):
    """Tests for the count_filters detection pipeline."""

    def setUp(self) -> None:
        """Create a synthetic image with circles for detection."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.image_path = os.path.join(self.temp_dir.name, "circles.png")

        image = np.full((400, 400, 3), 255, dtype=np.uint8)
        cv2.circle(image, (100, 100), 40, (0, 0, 0), -1)
        cv2.circle(image, (250, 100), 40, (0, 0, 0), -1)
        cv2.circle(image, (175, 250), 40, (0, 0, 0), -1)
        cv2.imwrite(self.image_path, image)

    def tearDown(self) -> None:
        """Clean up the temporary directory."""
        self.temp_dir.cleanup()

    def test_count_filters_watershed_success(self) -> None:
        """Watershed detection should succeed and return original + overlay images."""
        result = count_filters(self.image_path, DEFAULT_PARAMS)

        self.assertTrue(result["success"])
        self.assertIsNone(result["error"])
        self.assertIsNotNone(result["original"])
        self.assertIsNotNone(result["overlay"])
        self.assertGreaterEqual(result["count"], 0)

    def test_count_filters_hough_success(self) -> None:
        """Hough detection should succeed and return original + overlay images."""
        params = {**DEFAULT_PARAMS, "algorithm": "hough"}
        result = count_filters(self.image_path, params)

        self.assertTrue(result["success"])
        self.assertIsNone(result["error"])
        self.assertIsNotNone(result["original"])
        self.assertIsNotNone(result["overlay"])
        self.assertGreaterEqual(result["count"], 0)

    def test_count_filters_invalid_path(self) -> None:
        """An invalid image path should return success=False with an error."""
        result = count_filters("nonexistent_image.png", DEFAULT_PARAMS)

        self.assertFalse(result["success"])
        self.assertIsNotNone(result["error"])
        self.assertIsNone(result["original"])
        self.assertIsNone(result["overlay"])


class TestCounterSamples(unittest.TestCase):
    """Calibration-style tests against real sample photos."""

    def test_sample_images_detect_filters(self) -> None:
        """Watershed detection should find filters in each real sample photo."""
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        sample_files = [name for name in os.listdir(SAMPLES_DIR) if name.endswith(".jpg")]
        sample_files = [name for name in sample_files if name != "result_example.jpg"]

        for name in sample_files:
            image_path = os.path.join(SAMPLES_DIR, name)
            with self.subTest(sample=name):
                result = count_filters(image_path, DEFAULT_PARAMS)

                self.assertTrue(result["success"], result["error"])
                self.assertGreater(result["count"], 0)

                output_path = os.path.join(OUTPUT_DIR, f"{os.path.splitext(name)[0]}_overlay.jpg")
                cv2.imwrite(output_path, result["overlay"])
                print(f"{name}: count={result['count']} -> {output_path}")


if __name__ == "__main__":
    unittest.main()
