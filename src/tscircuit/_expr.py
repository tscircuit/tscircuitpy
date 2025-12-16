from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Expr:
    """Represents a raw TypeScript expression.

    Values wrapped in :class:`Expr` are emitted verbatim inside braces in the
    generated TSX without any additional quoting or escaping. This is useful for
    advanced props that expect imported identifiers or other non-literal values.
    """

    source: str

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.source
