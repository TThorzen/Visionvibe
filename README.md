# 비전검사 PoC 웹앱

제조 현장 이미지를 업로드하고, 관심 영역(ROI)을 조정한 뒤 간단한 규칙 기반 검사를 실행하는 학습·시연용 웹앱입니다.

## 준비물

- Windows 11
- Python 3.11 이상 설치
- Visual Studio Code

Python 설치 시 설치 프로그램의 **Add Python to PATH** 옵션을 선택하는 것을 권장합니다. 설치 후 VS Code에서 이 프로젝트 폴더를 엽니다.

## 가상환경 만들기

VS Code 메뉴에서 **터미널 → 새 터미널**을 열고 프로젝트 폴더에서 다음 명령을 한 줄씩 실행합니다.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

터미널에서 스크립트 실행이 차단되면 VS Code 터미널을 닫고 새로 열어 활성화를 다시 시도하세요. 그래도 막히면 프로젝트 폴더에서 아래 명령으로 가상환경 Python을 직접 사용할 수 있습니다.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 앱 실행

```powershell
python -m streamlit run app.py
```

Streamlit이 브라우저 탭을 열면 앱을 사용할 수 있습니다. 종료하려면 터미널에서 `Ctrl+C`를 누릅니다.

## 사용 방법

1. 사이드바에서 PNG, JPG/JPEG 또는 BMP 이미지 한 장 이상을 올립니다.
2. 시작 X/Y와 너비/높이 슬라이더로 검사할 ROI를 조정합니다. 기본 ROI는 이미지 중앙 80%입니다.
3. 최소/최대 허용 밝기와 범위 밖 픽셀 허용 비율을 설정합니다.
4. **검사 실행**을 눌러 원본과 ROI, 지표, OK/NG 및 점수를 확인합니다.
5. 여러 파일의 결과는 현재 브라우저 세션 동안 결과 표에 누적됩니다. **결과 초기화**를 누르면 지워집니다.

## 판정 규칙과 한계

- ROI의 평균 밝기, 밝기 표준편차, 설정 범위 밖 픽셀 비율을 계산합니다.
- 범위 밖 픽셀 비율이 허용 비율을 넘으면 `NG`, 그 외에는 `OK`입니다.
- 점수는 `100 × (1 - 범위 밖 비율 / 허용 비율)`로 계산하고 0~100 사이로 제한합니다. 허용 비율이 0이면 범위 밖 픽셀이 없는 경우 100점, 하나라도 있으면 0점입니다.
- 이 규칙과 초기 임계값은 시연용입니다. 점수는 불량 확률이나 현장 성능 보증이 아니며 실제 생산 품질 판정을 대체하지 않습니다. 대상 제품 샘플과 촬영 조건으로 임계값을 보정해야 합니다.
- 업로드 파일은 영구 저장하지 않으며 검사 이력은 현재 세션에만 보관됩니다.

## 자동 테스트

가상환경을 활성화한 상태에서 다음을 실행합니다.

```powershell
python -m unittest discover -s tests -v
```

테스트는 ROI 경계, RGBA 정규화, 손상 이미지 오류, 밝기 규칙의 OK/NG 결과와 잘못된 설정을 확인합니다.

## 프로젝트 문서

- `PRD.md`: 제품 요구사항 및 범위
- `TASKS.md`: 단계별 구현 목록
- `STATUS.md`: 진행 현황과 다음 작업
- `AGENTS.md`: 프로젝트 개발 및 문서 갱신 지침
