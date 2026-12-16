"""이미지 입력, ROI 경계 및 규칙 판정의 기본 자동 검사."""

import unittest
from io import BytesIO

from PIL import Image

from src.image_utils import clamp_roi, load_image, roi_from_percent
from src.inspectors.rule_based import RuleBasedInspector
from src.schemas import InspectionConfig


class ImageUtilityTests(unittest.TestCase):
    def test_roi_percentage_and_boundary_clamping(self) -> None:
        roi = roi_from_percent(100, 80, 10, 10, 80, 80)
        self.assertEqual((roi.x, roi.y, roi.width, roi.height), (10, 8, 80, 64))

        edge_roi = clamp_roi(90, 70, 30, 30, 100, 80)
        self.assertEqual((edge_roi.x, edge_roi.y, edge_roi.width, edge_roi.height), (70, 50, 30, 30))

    def test_upload_is_normalized_to_rgb(self) -> None:
        image_bytes = BytesIO()
        Image.new("RGBA", (12, 8), (100, 120, 140, 80)).save(image_bytes, format="PNG")
        image = load_image(image_bytes.getvalue())
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (12, 8))

    def test_invalid_image_is_reported(self) -> None:
        with self.assertRaisesRegex(ValueError, "이미지를 읽을 수 없습니다"):
            load_image(b"not an image")


class RuleBasedInspectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.inspector = RuleBasedInspector()
        self.image = Image.new("RGB", (40, 30), (120, 120, 120))
        self.roi = roi_from_percent(40, 30, 0, 0, 100, 100)

    def test_uniform_mid_brightness_is_ok(self) -> None:
        result = self.inspector.inspect(self.image, self.roi, InspectionConfig(), "ok.png")
        self.assertEqual(result.status, "OK")
        self.assertEqual(result.score, 100.0)
        self.assertEqual(result.engine_name, "rule_v1")

    def test_too_dark_image_is_ng(self) -> None:
        dark_image = Image.new("RGB", (40, 30), (0, 0, 0))
        result = self.inspector.inspect(dark_image, self.roi, InspectionConfig(), "ng.png")
        self.assertEqual(result.status, "NG")
        self.assertEqual(result.score, 0.0)

    def test_invalid_brightness_range_is_rejected(self) -> None:
        config = InspectionConfig(min_brightness=220, max_brightness=30)
        with self.assertRaisesRegex(ValueError, "최소 밝기"):
            self.inspector.inspect(self.image, self.roi, config, "bad-config.png")


if __name__ == "__main__":
    unittest.main()
