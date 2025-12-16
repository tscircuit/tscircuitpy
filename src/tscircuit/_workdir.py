from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional

from filelock import FileLock


class WorkdirManager:
    """Manages the shared .tscircuit-workdir project."""

    def __init__(self, root: Path | str = ".tscircuit-workdir/project") -> None:
        self.root = Path(root)
        self.lock_path = Path(str(self.root) + ".lock")

    @property
    def src_dir(self) -> Path:
        return self.root / "src"

    def ensure_initialized(self, tsci_path: str) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        lock = FileLock(self.lock_path)
        with lock:
            if (self.root / "tscircuit.config.json").exists():
                return
            subprocess.run([tsci_path, "init", "-y"], cwd=self.root, check=True)
            # Prefer tsci install, fall back to npm/bun if needed.
            try:
                subprocess.run([tsci_path, "install"], cwd=self.root, check=True)
            except subprocess.CalledProcessError:
                for candidate in (("npm", "install"), ("bun", "install")):
                    try:
                        subprocess.run(candidate, cwd=self.root, check=True)
                        break
                    except FileNotFoundError:
                        continue
