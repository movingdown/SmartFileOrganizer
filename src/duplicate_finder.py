"""파일 내용 해시(SHA-256)를 사용해 중복 파일을 찾는다."""

from __future__ import annotations

import hashlib
import logging
from collections import defaultdict
from pathlib import Path

logger = logging.getLogger(__name__)

_CHUNK = 64 * 1024  # 64 KiB


def _hash_file(path: Path) -> str:
    """대용량 파일도 메모리 부담 없이 처리하도록 청크 단위로 읽어 해시한다."""
    digest = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(_CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(
    directory: str | Path, *, recursive: bool = True
) -> dict[str, list[Path]]:
    """디렉터리 안에서 내용이 동일한 파일들을 묶어 돌려준다.

    먼저 파일 크기로 후보를 추리고, 같은 크기의 파일에 한해서만 해시를 계산해 속도를 높인다.

    반환:
        해시값 → 같은 내용을 가진 파일 경로 목록(2개 이상). 중복이 없으면 빈 dict.
    """
    root = Path(directory).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"폴더가 아닙니다: {root}")

    iterator = root.rglob("*") if recursive else root.iterdir()
    size_groups: dict[int, list[Path]] = defaultdict(list)
    for path in iterator:
        if path.is_file():
            try:
                size_groups[path.stat().st_size].append(path)
            except OSError as exc:
                logger.warning("파일 정보 조회 실패 %s: %s", path, exc)

    duplicates: dict[str, list[Path]] = defaultdict(list)
    for size, paths in size_groups.items():
        if len(paths) < 2:
            continue
        for path in paths:
            try:
                duplicates[_hash_file(path)].append(path)
            except OSError as exc:
                logger.warning("해시 계산 실패 %s: %s", path, exc)

    result = {h: ps for h, ps in duplicates.items() if len(ps) >= 2}
    logger.info(
        "중복 그룹 %d개 발견 (총 %d개 파일)",
        len(result),
        sum(len(v) for v in result.values()),
    )
    return result
