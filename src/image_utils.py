"""이미지 읽기, 채널 정규화 및 ROI 시각화 도우미."""

from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageOps, UnidentifiedImageError

from src.schemas import ROI


def load_image(file_bytes: bytes) -> Image.Image:
    """업로드된 이미지 바이트를 EXIF 방향까지 반영해 RGB 이미지로 연다."""

    try:
        with Image.open(BytesIO(file_bytes)) as source:
            image = ImageOps.exif_transpose(source)
            return image.convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as error:
        raise ValueError("이미지를 읽을 수 없습니다. PNG, JPG 또는 BMP 파일인지 확인해 주세요.") from error


def clamp_roi(x: int, y: int, width: int, height: int, image_width: int, image_height: int) -> ROI:
    """ROI를 이미지 경계 안으로 제한하고 최소 1픽셀 크기를 보장한다."""

    if image_width < 1 or image_height < 1:
        raise ValueError("이미지 크기가 올바르지 않습니다.")

    safe_width = max(1, min(int(width), image_width))
    safe_height = max(1, min(int(height), image_height))
    safe_x = max(0, min(int(x), image_width - safe_width))
    safe_y = max(0, min(int(y), image_height - safe_height))
    return ROI(safe_x, safe_y, safe_width, safe_height)


def roi_from_percent(
    image_width: int,
    image_height: int,
    x_percent: float,
    y_percent: float,
    width_percent: float,
    height_percent: float,
) -> ROI:
    """0~100 비율 입력을 이미지 픽셀 좌표로 변환한다."""

    x_ratio = min(max(float(x_percent), 0.0), 100.0) / 100.0
    y_ratio = min(max(float(y_percent), 0.0), 100.0) / 100.0
    width_ratio = min(max(float(width_percent), 0.1), 100.0) / 100.0
    height_ratio = min(max(float(height_percent), 0.1), 100.0) / 100.0
    width = max(1, round(image_width * width_ratio))
    height = max(1, round(image_height * height_ratio))
    x = round(image_width * x_ratio)
    y = round(image_height * y_ratio)
    return clamp_roi(x, y, width, height, image_width, image_height)


def crop_roi(image: Image.Image, roi: ROI) -> Image.Image:
    """검사 대상 ROI 이미지를 반환한다."""

    safe_roi = clamp_roi(roi.x, roi.y, roi.width, roi.height, *image.size)
    return image.crop((safe_roi.x, safe_roi.y, safe_roi.x + safe_roi.width, safe_roi.y + safe_roi.height))


def draw_roi_overlay(image: Image.Image, roi: ROI) -> Image.Image:
    """원본 복사본에 ROI 경계선을 그려 반환한다."""

    safe_roi = clamp_roi(roi.x, roi.y, roi.width, roi.height, *image.size)
    overlay = image.copy()
    draw = ImageDraw.Draw(overlay)
    right = safe_roi.x + safe_roi.width - 1
    bottom = safe_roi.y + safe_roi.height - 1
    draw.rectangle((safe_roi.x, safe_roi.y, right, bottom), outline=(255, 40, 40), width=max(2, min(image.size) // 300))
    return overlay


def to_grayscale_array(image: Image.Image) -> np.ndarray:
    """검사 계산을 위해 PIL 이미지 또는 채널 이미지를 8비트 회색조로 정규화한다."""

    if image.mode not in ("L", "RGB", "RGBA"):
        image = image.convert("RGB")
    return np.asarray(image.convert("L"), dtype=np.uint8)
