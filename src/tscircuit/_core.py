from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from ._expr import Expr


def _escape_string(value: str) -> str:
    """Escape a Python string for safe embedding in TSX."""

    return json.dumps(value)


def _to_ts_literal(value: Any) -> str:
    if isinstance(value, Expr):
        return value.source
    if isinstance(value, str):
        return _escape_string(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_to_ts_literal(item) for item in value) + "]"
    if isinstance(value, dict):
        parts = []
        for key, item in value.items():
            key_literal = _escape_string(str(key))
            parts.append(f"{key_literal}: {_to_ts_literal(item)}")
        return "{" + ", ".join(parts) + "}"
    raise TypeError(f"Unsupported TSX literal type: {type(value)!r}")


def _format_prop_value(value: Any) -> str:
    if isinstance(value, Expr):
        return "{" + value.source + "}"
    if isinstance(value, str):
        return _escape_string(value)
    if isinstance(value, bool):
        return "{true}" if value else "{false}"
    if isinstance(value, (int, float, list, dict)):
        return "{" + _to_ts_literal(value) + "}"
    raise TypeError(f"Unsupported prop value: {type(value)!r}")


@dataclass
class Component:
    """Base class for all tscircuit components."""

    __tsx_tag__: str = field(init=False, default="")
    _extra_props: Dict[str, Any] = field(default_factory=dict, init=False, repr=False)

    def _iter_props(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {}
        for field_def in dataclasses.fields(self):
            if not field_def.init:
                continue
            if field_def.name.startswith("_"):
                continue
            data[field_def.name] = getattr(self, field_def.name)
        data.update(self._extra_props)
        return data

    def _format_props(self) -> str:
        parts: List[str] = []
        for key, value in self._iter_props().items():
            if value is None:
                continue
            formatted = _format_prop_value(value)
            parts.append(f"{key}={formatted}")
        return " ".join(parts)

    def to_tsx(self, indent: str = "") -> str:
        props = self._format_props()
        if props:
            return f"{indent}<{self.__tsx_tag__} {props} />"
        return f"{indent}<{self.__tsx_tag__} />"


@dataclass
class Board(Component):
    __tsx_tag__: str = field(init=False, default="board")
    width: Optional[float] = None
    height: Optional[float] = None
    children: List[Component] = field(default_factory=list, init=False, repr=False)

    def add(self, components: Iterable[Component]) -> None:
        self.children.extend(list(components))

    def to_tsx(self, indent: str = "") -> str:
        props = self._format_props()
        open_tag = f"{indent}<{self.__tsx_tag__} {props}>" if props else f"{indent}<{self.__tsx_tag__}>"
        if not self.children:
            return open_tag[:-1] + " />"
        parts = [open_tag]
        child_indent = indent + "  "
        for child in self.children:
            parts.append(child.to_tsx(child_indent))
        parts.append(f"{indent}</{self.__tsx_tag__}>")
        return "\n".join(parts)

    def render_until_settled(self) -> str:
        from ._runner import TsciRunner

        runner = TsciRunner()
        circuit = CircuitFile("board", self)
        return runner.build(circuit).circuit_json

    def get_pcb_svg(self) -> str:
        from ._runner import TsciRunner

        runner = TsciRunner()
        build_result = runner.build(CircuitFile("board", self))
        runner.export_pcb_svg(build_result)
        if build_result.pcb_svg is None:  # pragma: no cover - export populates this
            raise RuntimeError("PCB svg export did not produce output")
        return build_result.pcb_svg


@dataclass
class CircuitFile:
    filename_hint: str
    component: Component

    def render_tsx(self) -> str:
        body = self.component.to_tsx("  ")
        return (
            'import "@tscircuit/core";\n\n'
            "export default () => (\n"
            f"{body}\n"
            ");\n"
        )

    def hashed_filename(self) -> str:
        digest = hashlib.sha256(self.render_tsx().encode()).hexdigest()[:8]
        return f"{self.filename_hint}_{digest}.circuit.tsx"
