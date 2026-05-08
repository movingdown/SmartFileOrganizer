"""파일 확장자별 카테고리 정의 모듈.

확장자(소문자) → 카테고리 폴더명 매핑을 제공한다.
새 카테고리를 추가하려면 CATEGORY_MAP 에 항목만 추가하면 된다.
"""

from __future__ import annotations

CATEGORY_MAP: dict[str, str] = {
    # 이미지
    ".jpg": "이미지",
    ".jpeg": "이미지",
    ".png": "이미지",
    ".gif": "이미지",
    ".bmp": "이미지",
    ".svg": "이미지",
    ".webp": "이미지",
    ".heic": "이미지",
    ".tiff": "이미지",
    # 문서
    ".pdf": "문서",
    ".doc": "문서",
    ".docx": "문서",
    ".hwp": "문서",
    ".hwpx": "문서",
    ".txt": "문서",
    ".md": "문서",
    ".rtf": "문서",
    ".odt": "문서",
    ".xls": "문서",
    ".xlsx": "문서",
    ".csv": "문서",
    ".ppt": "문서",
    ".pptx": "문서",
    # 동영상
    ".mp4": "동영상",
    ".avi": "동영상",
    ".mkv": "동영상",
    ".mov": "동영상",
    ".wmv": "동영상",
    ".flv": "동영상",
    ".webm": "동영상",
    # 음악
    ".mp3": "음악",
    ".wav": "음악",
    ".flac": "음악",
    ".aac": "음악",
    ".ogg": "음악",
    ".m4a": "음악",
    # 압축파일
    ".zip": "압축파일",
    ".rar": "압축파일",
    ".7z": "압축파일",
    ".tar": "압축파일",
    ".gz": "압축파일",
    ".bz2": "압축파일",
    ".xz": "압축파일",
    # 프로그램/설치
    ".exe": "프로그램",
    ".msi": "프로그램",
    ".bat": "프로그램",
    ".sh": "프로그램",
    ".apk": "프로그램",
    ".dmg": "프로그램",
    # 코드
    ".py": "코드",
    ".java": "코드",
    ".js": "코드",
    ".ts": "코드",
    ".html": "코드",
    ".css": "코드",
    ".json": "코드",
    ".xml": "코드",
    ".c": "코드",
    ".cpp": "코드",
    ".h": "코드",
    ".cs": "코드",
    ".go": "코드",
    ".rs": "코드",
}

DEFAULT_CATEGORY = "기타"


def get_category(extension: str) -> str:
    """주어진 확장자에 해당하는 카테고리명을 돌려준다.

    인자:
        extension: ".pdf" 처럼 점이 포함된 확장자(대소문자 무관).
    """
    return CATEGORY_MAP.get(extension.lower(), DEFAULT_CATEGORY)
