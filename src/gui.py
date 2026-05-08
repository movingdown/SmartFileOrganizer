"""SmartFileOrganizer Tkinter GUI."""

from __future__ import annotations

import logging
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import duplicate_finder, old_file_finder, organizer
from .logger_config import setup_logger

logger = logging.getLogger(__name__)


class _TextHandler(logging.Handler):
    """로그 레코드를 Tkinter Text 위젯으로 흘려보내는 핸들러.

    백그라운드 스레드에서 호출되더라도 큐를 거쳐 메인 스레드에서만 위젯을 갱신한다.
    """

    def __init__(self, log_queue: queue.Queue):
        super().__init__()
        self.log_queue = log_queue

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.log_queue.put_nowait(self.format(record))
        except Exception:
            self.handleError(record)


class App:
    def __init__(self) -> None:
        setup_logger()
        self.log_queue: queue.Queue = queue.Queue()
        self.root = tk.Tk()
        self.root.title("SmartFileOrganizer — 파일 자동 정리")
        self.root.geometry("860x640")
        self._build_widgets()
        self._attach_log_handler()
        self.root.after(120, self._drain_log_queue)

    # UI 구성 ------------------------------------------------------------

    def _build_widgets(self) -> None:
        pad = {"padx": 8, "pady": 4}

        top = ttk.Frame(self.root)
        top.pack(fill=tk.X, **pad)
        ttk.Label(top, text="폴더:").pack(side=tk.LEFT)
        default = str(Path.home() / "Downloads")
        self.path_var = tk.StringVar(value=default)
        ttk.Entry(top, textvariable=self.path_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=4
        )
        ttk.Button(top, text="찾아보기...", command=self._browse).pack(side=tk.LEFT)

        actions = ttk.Frame(self.root)
        actions.pack(fill=tk.X, **pad)
        ttk.Button(
            actions,
            text="정리 미리보기",
            command=lambda: self._run_organize(dry=True),
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            actions,
            text="정리 실행",
            command=lambda: self._run_organize(dry=False),
        ).pack(side=tk.LEFT, padx=2)
        ttk.Button(
            actions, text="중복 파일 검사", command=self._run_duplicates
        ).pack(side=tk.LEFT, padx=2)

        ttk.Label(actions, text="     기준일수:").pack(side=tk.LEFT)
        self.days_var = tk.IntVar(value=180)
        ttk.Spinbox(
            actions, from_=1, to=3650, textvariable=self.days_var, width=6
        ).pack(side=tk.LEFT)
        ttk.Button(
            actions, text="오래된 파일 검사", command=self._run_old
        ).pack(side=tk.LEFT, padx=2)

        log_frame = ttk.LabelFrame(self.root, text="로그")
        log_frame.pack(fill=tk.BOTH, expand=True, **pad)
        self.log_text = tk.Text(log_frame, wrap="word", height=20, state="disabled")
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        self.status_var = tk.StringVar(value="준비됨")
        ttk.Label(self.root, textvariable=self.status_var, anchor="w").pack(
            fill=tk.X, padx=8, pady=(0, 6)
        )

    # 로그 ---------------------------------------------------------------

    def _attach_log_handler(self) -> None:
        root = logging.getLogger()
        if any(isinstance(h, _TextHandler) for h in root.handlers):
            return
        handler = _TextHandler(self.log_queue)
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S")
        )
        root.addHandler(handler)

    def _drain_log_queue(self) -> None:
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self.log_text.config(state="normal")
                self.log_text.insert("end", msg + "\n")
                self.log_text.see("end")
                self.log_text.config(state="disabled")
        except queue.Empty:
            pass
        self.root.after(120, self._drain_log_queue)

    # 동작 ---------------------------------------------------------------

    def _browse(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.path_var.get())
        if chosen:
            self.path_var.set(chosen)

    def _selected_path(self) -> Path | None:
        path = Path(self.path_var.get()).expanduser()
        if not path.is_dir():
            messagebox.showerror("오류", f"폴더를 찾을 수 없습니다:\n{path}")
            return None
        return path

    def _run_in_thread(self, label: str, target) -> None:
        self.status_var.set(f"{label} 실행 중...")

        def runner() -> None:
            try:
                target()
            except Exception as exc:
                logger.exception("%s 중 오류: %s", label, exc)
            finally:
                self.root.after(0, lambda: self.status_var.set("준비됨"))

        threading.Thread(target=runner, daemon=True).start()

    def _run_organize(self, *, dry: bool) -> None:
        path = self._selected_path()
        if path is None:
            return
        if not dry:
            ok = messagebox.askyesno(
                "확인", f"정말 다음 폴더의 파일을 옮길까요?\n\n{path}"
            )
            if not ok:
                return
        self._run_in_thread(
            "미리보기" if dry else "정리",
            lambda: organizer.organize_directory(path, dry_run=dry),
        )

    def _run_duplicates(self) -> None:
        path = self._selected_path()
        if path is None:
            return

        def task() -> None:
            groups = duplicate_finder.find_duplicates(path)
            if not groups:
                logger.info("중복 파일이 없습니다.")
                return
            for i, (digest, files) in enumerate(groups.items(), 1):
                logger.info(
                    "중복 그룹 #%d (%d개) hash=%s...",
                    i,
                    len(files),
                    digest[:10],
                )
                for f in files:
                    logger.info("    - %s", f)

        self._run_in_thread("중복 검사", task)

    def _run_old(self) -> None:
        path = self._selected_path()
        if path is None:
            return
        days = int(self.days_var.get())

        def task() -> None:
            results = old_file_finder.find_old_files(path, days=days)
            if not results:
                logger.info("%d일 이상 된 파일이 없습니다.", days)
                return
            for fpath, elapsed in results[:200]:
                logger.info("[%d일 경과] %s", elapsed, fpath)
            if len(results) > 200:
                logger.info("...외 %d개 (상위 200개만 표시)", len(results) - 200)

        self._run_in_thread("오래된 파일 검사", task)

    def run(self) -> None:
        self.root.mainloop()
