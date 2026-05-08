"""콘솔 / 파일에 동일한 형식으로 로그를 남기는 루트 로거를 구성한다.

GUI 화면 출력용 핸들러는 `gui` 모듈에서 별도로 추가한다.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_MARKER = "_smart_organizer"


def setup_logger(log_dir: str | Path = "logs") -> logging.Logger:
    """루트 로거를 한 번만 구성해 돌려준다(중복 호출에 안전)."""
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    if any(getattr(h, _MARKER, False) for h in root.handlers):
        return root

    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

    file_handler = RotatingFileHandler(
        log_path / "organizer.log",
        maxBytes=512 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    setattr(file_handler, _MARKER, True)
    root.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    setattr(console_handler, _MARKER, True)
    root.addHandler(console_handler)

    return root
