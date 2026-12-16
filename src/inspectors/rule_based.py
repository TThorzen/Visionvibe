"""머신러닝 없이 밝기 규칙으로 검사하는 v1 엔진."""

from datetime import datetime

import numpy as np
from PIL import Image

from src.image_utils import crop_roi, to_grayscale_array
from src.inspectors.base import BaseInspector
from src.schemas import InspectionConfig, InspectionResult, ROI


class RuleBasedInspector(BaseInspector):
    """평균 밝기와 허용 범위 밖 픽셀 비율을 이용해 판정한다."""

    engine_name = "rule_v1"

    def inspect(
        self,
        image: Image.Image,
        roi: ROI,
        config: InspectionConfig,
        filename: str,
    ) -> InspectionResult:
        if config.min_brightness >= config.max_brightness:
            raise ValueError("최소 밝기는 최대 밝기보다 작아야 합니다.")
        if not 0.0 <= config.max_out_of_range_ratio <= 1.0:
            raise ValueError("허용 픽셀 비율은 0~100% 범위여야 합니다.")

        gray = to_grayscale_array(crop_roi(image, roi))
        if gray.size == 0:
            raise ValueError("ROI가 비어 있습니다. ROI 위치와 크기를 확인해 주세요.")

        mean_brightness = float(np.mean(gray))
        brightness_std = float(np.std(gray))
        out_of_range_ratio = float(
            np.count_nonzero((gray < config.min_brightness) | (gray > config.max_brightness)) / gray.size
        )
        status = "NG" if out_of_range_ratio > config.max_out_of_range_ratio else "OK"

        # 허용 범위 밖 픽셀 비율이 기준을 모두 사용하면 점수 0, 없으면 100이다.
        if config.max_out_of_range_ratio == 0:
            score = 100.0 if out_of_range_ratio == 0 else 0.0
        else:
            score = max(0.0, min(100.0, 100.0 * (1.0 - out_of_range_ratio / config.max_out_of_range_ratio)))

        reasons = [
            f"허용 밝기 범위: {config.min_brightness}~{config.max_brightness} (0~255)",
            f"범위 밖 픽셀 비율: {out_of_range_ratio * 100:.2f}% (허용 최대 {config.max_out_of_range_ratio * 100:.2f}%)",
        ]
        return InspectionResult(
            status=status,
            score=round(score, 2),
            metrics={
                "mean_brightness": mean_brightness,
                "brightness_std": brightness_std,
                "out_of_range_ratio": out_of_range_ratio,
            },
            reasons=reasons,
            engine_name=self.engine_name,
            inspected_at=datetime.now().astimezone().isoformat(timespec="seconds"),
            filename=filename,
            roi=roi,
        )
