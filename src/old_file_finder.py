"""오랫동안 손대지 않은 파일을 찾는다."""

from __future__ import annotations

import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def find_old_files(
    directory: str | Path,
    *,
    days: int = 180,
    recursive: bool = True,
) -> list[tuple[Path, int]]:
    """`days`일보다 오래 수정되지 않은 파일을 찾는다.

    반환:
        (경로, 마지막 수정 후 경과 일수) 튜플 목록을 경과 일수 내림차순으로 정렬해 돌려준다.
    """
    root = Path(directory).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"폴더가 아닙니다: {root}")

    now = time.time()
    threshold_seconds = days * 86400
    iterator = root.rglob("*") if recursive else root.iterdir()
    results: list[tuple[Path, int]] = []
    for path in iterator:
        if not path.is_file():
            continue
        try:
            mtime = path.stat().st_mtime
        except OSError as exc:
            logger.warning("파일 정보 조회 실패 %s: %s", path, exc)
            continue
        elapsed = now - mtime
        if elapsed >= threshold_seconds:
            results.append((path, int(elapsed // 86400)))

    results.sort(key=lambda item: item[1], reverse=True)
    logger.info("%d일 이상 미사용 파일 %d개 발견", days, len(results))
    return results
