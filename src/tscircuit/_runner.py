from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from filelock import FileLock

from ._core import CircuitFile
from ._workdir import WorkdirManager


class TsciMissingError(RuntimeError):
    pass


@dataclass
class BuildResult:
    circuit_json_path: Path
    circuit_json: str
    pcb_svg_path: Optional[Path] = None
    pcb_svg: Optional[str] = None


class TsciRunner:
    def __init__(self, workdir: Optional[WorkdirManager] = None) -> None:
        self.workdir = workdir or WorkdirManager()
        self._tsci_path: Optional[str] = None

    def ensure_tsci(self) -> str:
        if self._tsci_path:
            return self._tsci_path
        candidate = shutil.which("tsci")
        if not candidate:
            raise TsciMissingError(
                "tsci is required. Install Node (npm or bun) then run `npm install -g tscircuit` "
                "or `bun install --global tscircuit`."
            )
        try:
            subprocess.run([candidate, "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as exc:  # pragma: no cover - external failure
            raise TsciMissingError("tsci exists but failed to run; reinstall tscircuit CLI") from exc
        self._tsci_path = candidate
        return candidate

    def build(self, circuit: CircuitFile) -> BuildResult:
        tsci = self.ensure_tsci()
        self.workdir.ensure_initialized(tsci)
        lock = FileLock(self.workdir.lock_path)
        with lock:
            circuit_tsx = circuit.render_tsx()
            filename = circuit.hashed_filename()
            rel_path = Path("src/generated") / filename
            src_path = self.workdir.root / rel_path
            src_path.parent.mkdir(parents=True, exist_ok=True)
            if not src_path.exists() or src_path.read_text() != circuit_tsx:
                src_path.write_text(circuit_tsx)
            dist_json_path = self._dist_json_path(rel_path)
            if not dist_json_path.exists() or dist_json_path.stat().st_mtime < src_path.stat().st_mtime:
                subprocess.run([tsci, "build", str(rel_path)], cwd=self.workdir.root, check=True)
            if not dist_json_path.exists():  # pragma: no cover - relies on tsci
                raise FileNotFoundError(f"Expected build output at {dist_json_path}")
            circuit_json = dist_json_path.read_text()
        return BuildResult(circuit_json_path=dist_json_path, circuit_json=circuit_json)

    def export_pcb_svg(self, build_result: BuildResult) -> BuildResult:
        tsci = self.ensure_tsci()
        circuit_json_path = build_result.circuit_json_path
        svg_path = circuit_json_path.parent / "pcb.svg"
        lock = FileLock(self.workdir.lock_path)
        with lock:
            if not svg_path.exists() or svg_path.stat().st_mtime < circuit_json_path.stat().st_mtime:
                subprocess.run(
                    [tsci, "export", str(circuit_json_path), "-f", "pcb-svg", "-o", str(svg_path)],
                    cwd=self.workdir.root,
                    check=True,
                )
            if not svg_path.exists():  # pragma: no cover - relies on tsci
                raise FileNotFoundError(f"Expected exported PCB svg at {svg_path}")
            build_result.pcb_svg_path = svg_path
            build_result.pcb_svg = svg_path.read_text()
        return build_result

    def _dist_json_path(self, rel_source: Path) -> Path:
        dist_rel = rel_source.with_suffix("")
        if dist_rel.suffix == ".circuit":
            dist_rel = dist_rel.with_suffix("")
        return self.workdir.root / "dist" / dist_rel / "circuit.json"
