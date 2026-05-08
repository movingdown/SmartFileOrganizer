"""다운로드 폴더 등 임의 디렉터리 안의 파일들을 카테고리별 하위 폴더로 정리한다."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import Iterable

from .categories import get_category

logger = logging.getLogger(__name__)


def _resolve_destination(dest_dir: Path, filename: str) -> Path:
    """이미 같은 이름의 파일이 있으면 ' (1)', ' (2)' 식으로 번호를 붙여 충돌을 피한다."""
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def iter_files(source: Path) -> Iterable[Path]:
    """source 디렉터리 바로 아래의 일반 파일만 순회한다(하위 폴더는 진입하지 않음)."""
    for entry in source.iterdir():
        if entry.is_file():
            yield entry


def organize_directory(source: str | Path, *, dry_run: bool = False) -> dict:
    """source 디렉터리의 파일들을 카테고리 하위 폴더로 옮긴다.

    인자:
        source: 정리할 폴더 경로.
        dry_run: True 면 실제로 옮기지 않고 어떤 작업이 일어날지 로그만 남긴다.

    반환:
        {"moved": int, "skipped": int, "categories": {카테고리명: 파일수}}
    """
    source_path = Path(source).expanduser().resolve()
    if not source_path.is_dir():
        raise NotADirectoryError(f"폴더가 아닙니다: {source_path}")

    stats: dict = {"moved": 0, "skipped": 0, "categories": {}}
    logger.info("정리 시작: %s (dry_run=%s)", source_path, dry_run)

    for file_path in iter_files(source_path):
        # 숨김 파일은 건드리지 않는다.
        if file_path.name.startswith("."):
            stats["skipped"] += 1
            logger.debug("숨김 파일 건너뜀: %s", file_path.name)
            continue

        category = get_category(file_path.suffix)
        dest_dir = source_path / category
        if not dry_run:
            dest_dir.mkdir(exist_ok=True)
        dest = _resolve_destination(dest_dir, file_path.name)

        if dry_run:
            logger.info("[미리보기] %s → %s/", file_path.name, category)
        else:
            try:
                shutil.move(str(file_path), str(dest))
                logger.info("이동: %s → %s/%s", file_path.name, category, dest.name)
            except OSError as exc:
                stats["skipped"] += 1
                logger.error("이동 실패 %s: %s", file_path.name, exc)
                continue

        stats["moved"] += 1
        stats["categories"][category] = stats["categories"].get(category, 0) + 1

    logger.info(
        "정리 완료: 이동 %d개, 건너뜀 %d개", stats["moved"], stats["skipped"]
    )
    return stats
