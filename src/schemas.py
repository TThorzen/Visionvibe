"""검사 입력과 출력에서 함께 사용하는 데이터 구조."""

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass(frozen=True)
class ROI:
    """원본 이미지 안의 관심 영역을 픽셀 좌표로 표현한다."""

    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True)
class InspectionConfig:
    """규칙 검사에서 사용하는 임계값 설정."""

    min_brightness: int = 30
    max_brightness: int = 225
    max_out_of_range_ratio: float = 0.05


@dataclass
class InspectionResult:
    """검사기 종류와 관계없이 UI가 표시하는 공통 결과."""

    status: Literal["OK", "NG"]
    score: float
    metrics: dict[str, float]
    reasons: list[str]
    engine_name: str
    inspected_at: str
    filename: str
    roi: ROI
    details: dict[str, Any] = field(default_factory=dict)
