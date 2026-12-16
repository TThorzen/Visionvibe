"""모든 검사 엔진이 따르는 공통 인터페이스."""

from abc import ABC, abstractmethod

from PIL import Image

from src.schemas import InspectionConfig, InspectionResult, ROI


class BaseInspector(ABC):
    """UI가 특정 판정 알고리즘에 묶이지 않도록 하는 기본 검사기."""

    engine_name = "base"

    @abstractmethod
    def inspect(
        self,
        image: Image.Image,
        roi: ROI,
        config: InspectionConfig,
        filename: str,
    ) -> InspectionResult:
        """이미지 ROI를 검사해 공통 결과를 돌려준다."""
