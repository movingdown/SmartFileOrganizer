# SmartFileOrganizer

다운로드 폴더처럼 파일이 뒤섞여 있는 디렉터리를 **확장자 기준으로 자동 분류**해 주는 Python 데스크톱 도구입니다.
Tkinter GUI 를 제공하며, **외부 라이브러리 없이 표준 라이브러리만으로 동작**하므로 Python 만 설치되어 있으면 바로 실행할 수 있습니다.

## 주요 기능

- **자동 정리** — 다운로드 폴더 등 임의 폴더의 파일을 카테고리별 하위 폴더로 이동
- **확장자별 분류** — 이미지 / 문서 / 동영상 / 음악 / 압축파일 / 프로그램 / 코드 / 기타
- **폴더 자동 생성** — 카테고리 폴더가 없으면 자동 생성
- **중복 파일 감지** — SHA-256 해시 기반 (같은 크기 파일끼리만 비교해 속도 최적화)
- **오래된 파일 탐색** — 마지막 수정일 기준 N일 이상 된 파일 찾기
- **로그 출력** — GUI / 콘솔 / `logs/organizer.log` 파일에 동시 출력
- **미리보기 모드** — 실제로 옮기기 전에 어떤 파일이 어디로 갈지 먼저 확인 가능
- **이름 충돌 처리** — 같은 이름 파일이 있으면 ` (1)`, ` (2)` 형태로 자동 번호 부여

## 화면 구성

```
┌─ SmartFileOrganizer ────────────────────────────────────┐
│ 폴더: [C:/Users/oem/Downloads          ] [찾아보기...]  │
│ [정리 미리보기] [정리 실행] [중복 파일 검사]            │
│         기준일수: [180] [오래된 파일 검사]              │
│ ┌─ 로그 ─────────────────────────────────────────────┐  │
│ │ 14:21 [INFO] 정리 시작: C:/Users/oem/Downloads    │  │
│ │ 14:21 [INFO] 이동: report.pdf → 문서/report.pdf   │  │
│ │ 14:21 [INFO] 이동: cat.png    → 이미지/cat.png    │  │
│ │ 14:21 [INFO] 정리 완료: 이동 24개, 건너뜀 0개     │  │
│ └───────────────────────────────────────────────────┘  │
│ 준비됨                                                  │
└─────────────────────────────────────────────────────────┘
```

## 설치 및 실행

### 요구 사항

- **Python 3.9 이상** (Tkinter 는 Python 에 기본 포함되어 있습니다)
- 별도 패키지 설치 불필요

### 실행 방법

```powershell
# 1) 저장소 클론
git clone https://github.com/<your-id>/SmartFileOrganizer.git
cd SmartFileOrganizer

# 2) 실행
python main.py
```

> Windows 에서 `python` 명령이 동작하지 않으면 `py main.py` 로 실행하세요.

## 프로젝트 구조

```
SmartFileOrganizer/
├── README.md
├── requirements.txt        # (참고용 — 외부 의존성 없음)
├── .gitignore
├── main.py                 # 진입점
└── src/
    ├── __init__.py
    ├── categories.py       # 확장자 → 카테고리 매핑
    ├── organizer.py        # 정리(파일 이동) 로직
    ├── duplicate_finder.py # 중복 파일 감지
    ├── old_file_finder.py  # 오래된 파일 탐색
    ├── logger_config.py    # 로깅 설정
    └── gui.py              # Tkinter UI
```

## 사용 예시

### 1. 다운로드 폴더 정리

1. 프로그램을 실행하면 기본 경로가 `~/Downloads` 로 채워져 있습니다.
2. **정리 미리보기** 를 눌러 어떤 파일이 어디로 이동할지 로그에서 먼저 확인합니다.
3. 결과가 마음에 들면 **정리 실행** 을 누릅니다.

정리 후 폴더 구조 예:

```
Downloads/
├── 이미지/    (.jpg, .png, ...)
├── 문서/      (.pdf, .docx, .hwp, ...)
├── 동영상/    (.mp4, .mkv, ...)
├── 압축파일/  (.zip, .7z, ...)
└── 기타/      (분류되지 않은 파일)
```

### 2. 중복 파일 찾기

같은 파일을 여러 번 받은 경우 **중복 파일 검사** 버튼을 누르면 같은 내용의 파일들을 그룹으로 묶어 로그에 출력합니다.

```
중복 그룹 #1 (3개) hash=9f86d0818...
    - C:/Users/oem/Downloads/이미지/photo.jpg
    - C:/Users/oem/Downloads/이미지/photo (1).jpg
    - C:/Users/oem/Downloads/기타/photo_copy.jpg
```

### 3. 오래된 파일 정리

기준 일수(기본 180일)를 입력하고 **오래된 파일 검사** 를 누르면, 해당 기간 이상 손대지 않은 파일이 경과 일수 순으로 표시됩니다.

## 카테고리 커스터마이징

`src/categories.py` 의 `CATEGORY_MAP` 딕셔너리에 항목만 추가하면 새 확장자가 즉시 인식됩니다.

```python
CATEGORY_MAP = {
    ...
    ".epub": "문서",   # 새 항목 추가
    ".pak":  "게임",   # 새 카테고리도 자유롭게
}
```

## 로그

- 실행 중에는 GUI 하단 로그 창에 실시간으로 표시됩니다.
- 동일한 내용이 `logs/organizer.log` 파일에도 기록됩니다(파일 크기 512KB 마다 회전, 최대 3개 보관).

## 안전 장치

- 정리 실행 시 **확인 대화상자** 로 한 번 더 묻습니다.
- 같은 이름 파일을 덮어쓰지 않고 ` (1)`, ` (2)` 처럼 번호를 붙입니다.
- 미리보기 모드에서는 어떠한 파일도 이동하지 않습니다.
- 모든 무거운 작업은 백그라운드 스레드에서 실행되어 GUI 가 멈추지 않습니다.

## 모듈 단독 사용

GUI 를 거치지 않고 코드에서 바로 사용할 수도 있습니다.

```python
from src.organizer import organize_directory
from src.duplicate_finder import find_duplicates
from src.old_file_finder import find_old_files
from src.logger_config import setup_logger

setup_logger()

organize_directory("~/Downloads", dry_run=True)         # 미리보기
organize_directory("~/Downloads")                       # 실제 정리
find_duplicates("~/Downloads")                          # 중복 파일
find_old_files("~/Downloads", days=365)                 # 1년 이상 미사용
```

## 라이선스

MIT License.

---

포트폴리오용 학습 프로젝트로 작성되었습니다. 자유롭게 포크해 사용하세요.
