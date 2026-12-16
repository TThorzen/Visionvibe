"""제조현장 비전검사 PoC의 Streamlit 사용자 화면."""

from dataclasses import asdict

import pandas as pd
import streamlit as st

from src.image_utils import draw_roi_overlay, load_image, roi_from_percent
from src.inspectors.rule_based import RuleBasedInspector
from src.schemas import InspectionConfig


st.set_page_config(page_title="비전검사 PoC", page_icon="🔎", layout="wide")


def format_result_row(result: object) -> dict[str, object]:
    """결과 객체를 표에 표시할 간단한 한 행으로 바꾼다."""

    row = asdict(result)
    roi = row.pop("roi")
    metrics = row.pop("metrics")
    reasons = row.pop("reasons")
    row.pop("details", None)
    row["ROI"] = f"x={roi['x']}, y={roi['y']}, w={roi['width']}, h={roi['height']}"
    row["평균 밝기"] = round(metrics["mean_brightness"], 2)
    row["밝기 표준편차"] = round(metrics["brightness_std"], 2)
    row["범위 밖 비율(%)"] = round(metrics["out_of_range_ratio"] * 100, 2)
    row["판정 근거"] = " / ".join(reasons)
    row["판정"] = row.pop("status")
    row["점수"] = row.pop("score")
    row["검사 시각"] = row.pop("inspected_at")
    row["파일명"] = row.pop("filename")
    row["검사 엔진"] = row.pop("engine_name")
    return row


st.title("제조현장 비전검사 PoC")
st.caption("규칙 기반 이미지 검사 시연용 앱 · 검사 결과는 실제 품질 보증을 대체하지 않습니다.")

with st.sidebar:
    st.header("검사 설정")
    uploaded_files = st.file_uploader(
        "검사 이미지 업로드",
        type=["png", "jpg", "jpeg", "bmp"],
        accept_multiple_files=True,
        help="PNG, JPG/JPEG, BMP 이미지 파일을 선택하세요.",
    )

    st.subheader("ROI 위치·크기 (%)")
    x_percent = st.slider("시작 X", 0, 100, 10)
    y_percent = st.slider("시작 Y", 0, 100, 10)
    width_percent = st.slider("너비", 1, 100, 80)
    height_percent = st.slider("높이", 1, 100, 80)

    st.subheader("밝기 규칙 (0~255)")
    min_brightness = st.slider("최소 허용 밝기", 0, 254, 30)
    max_brightness = st.slider("최대 허용 밝기", 1, 255, 225)
    max_out_ratio_percent = st.slider("범위 밖 픽셀 허용 비율 (%)", 0, 100, 5)
    run_inspection = st.button("검사 실행", type="primary", use_container_width=True)
    clear_history = st.button("결과 초기화", use_container_width=True)

if "inspection_history" not in st.session_state:
    st.session_state.inspection_history = []
if clear_history:
    st.session_state.inspection_history = []
    st.success("현재 세션 검사 결과를 초기화했습니다.")

if not uploaded_files:
    st.info("왼쪽에서 검사 이미지를 업로드하면 원본 이미지와 ROI를 확인할 수 있습니다.")
else:
    usable_images: list[tuple[object, object, object]] = []
    for uploaded_file in uploaded_files:
        try:
            image = load_image(uploaded_file.getvalue())
            usable_images.append((uploaded_file, image, None))
        except ValueError as error:
            st.error(f"{uploaded_file.name}: {error}")

    if usable_images:
        preview_file, preview_image, _ = usable_images[0]
        image_width, image_height = preview_image.size
        roi = roi_from_percent(
            image_width,
            image_height,
            x_percent,
            y_percent,
            width_percent,
            height_percent,
        )

        st.subheader("이미지 미리보기")
        st.caption(
            f"선택된 파일 {len(usable_images)}개 · 미리보기: {preview_file.name} "
            f"({image_width} × {image_height} px) · ROI: x={roi.x}, y={roi.y}, "
            f"너비={roi.width}, 높이={roi.height} px"
        )
        original_column, roi_column = st.columns(2)
        with original_column:
            st.markdown("**원본 이미지와 ROI 영역**")
            st.image(draw_roi_overlay(preview_image, roi), use_container_width=True)
        with roi_column:
            st.markdown("**ROI 잘라 보기**")
            st.image(preview_image.crop((roi.x, roi.y, roi.x + roi.width, roi.y + roi.height)), use_container_width=True)

        if run_inspection:
            if min_brightness >= max_brightness:
                st.error("최소 허용 밝기는 최대 허용 밝기보다 작게 설정해 주세요.")
            else:
                config = InspectionConfig(
                    min_brightness=min_brightness,
                    max_brightness=max_brightness,
                    max_out_of_range_ratio=max_out_ratio_percent / 100,
                )
                inspector = RuleBasedInspector()
                new_results = []
                for uploaded_file, image, _ in usable_images:
                    file_roi = roi_from_percent(
                        image.width,
                        image.height,
                        x_percent,
                        y_percent,
                        width_percent,
                        height_percent,
                    )
                    try:
                        result = inspector.inspect(image, file_roi, config, uploaded_file.name)
                        new_results.append(result)
                    except ValueError as error:
                        st.error(f"{uploaded_file.name}: {error}")
                st.session_state.inspection_history = new_results + st.session_state.inspection_history

        latest_result = st.session_state.inspection_history[0] if st.session_state.inspection_history else None
        if latest_result:
            st.subheader("최신 검사 결과")
            status_color = "green" if latest_result.status == "OK" else "red"
            result_col, score_col, mean_col, out_col = st.columns(4)
            result_col.markdown(f"### :{status_color}[{latest_result.status}]")
            score_col.metric("판정 점수", f"{latest_result.score:.1f} / 100")
            mean_col.metric("ROI 평균 밝기", f"{latest_result.metrics['mean_brightness']:.1f} / 255")
            out_col.metric("범위 밖 픽셀", f"{latest_result.metrics['out_of_range_ratio'] * 100:.2f}%")
            st.caption(f"판정 엔진: `{latest_result.engine_name}` · 점수는 PoC 규칙 적합도이며 불량 확률이 아닙니다.")
            for reason in latest_result.reasons:
                st.write(f"- {reason}")

st.subheader("검사 결과 이력 (현재 세션)")
if st.session_state.inspection_history:
    history_rows = [format_result_row(result) for result in st.session_state.inspection_history]
    history_frame = pd.DataFrame(history_rows)
    ok_count = sum(result.status == "OK" for result in st.session_state.inspection_history)
    ng_count = len(st.session_state.inspection_history) - ok_count
    total_col, ok_col, ng_col = st.columns(3)
    total_col.metric("전체 검사", len(st.session_state.inspection_history))
    ok_col.metric("OK", ok_count)
    ng_col.metric("NG", ng_count)
    st.dataframe(history_frame, use_container_width=True, hide_index=True)
else:
    st.caption("아직 검사 결과가 없습니다. 이미지를 업로드하고 ‘검사 실행’을 눌러 주세요.")
