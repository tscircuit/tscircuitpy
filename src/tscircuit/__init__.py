"""tscircuit Python package bootstrap."""

from ._core import Board, CircuitFile, Component
from ._expr import Expr
from ._runner import BuildResult, TsciMissingError, TsciRunner
from ._generated import *  # noqa: F401,F403
from ._generated import components as _generated_components

__version__ = "0.0.1"


class Resistor(_generated_components.Resistor):
    def __init__(self, val=None, x=None, **kwargs):
        resistance = kwargs.pop("resistance", None)
        if val is not None and resistance is None:
            resistance = val
        pcb_x = kwargs.pop("pcbX", None)
        if x is not None and pcb_x is None:
            pcb_x = x
        super().__init__()
        if resistance is not None:
            self._extra_props["resistance"] = resistance
        if pcb_x is not None:
            self._extra_props["pcbX"] = pcb_x
        for key, value in kwargs.items():
            self._extra_props[key] = value


class Capacitor(_generated_components.Capacitor):
    def __init__(self, val=None, x=None, **kwargs):
        capacitance = kwargs.pop("capacitance", None)
        if val is not None and capacitance is None:
            capacitance = val
        pcb_x = kwargs.pop("pcbX", None)
        if x is not None and pcb_x is None:
            pcb_x = x
        super().__init__()
        if capacitance is not None:
            self._extra_props["capacitance"] = capacitance
        if pcb_x is not None:
            self._extra_props["pcbX"] = pcb_x
        for key, value in kwargs.items():
            self._extra_props[key] = value


__all__ = [
    "Board",
    "BuildResult",
    "Capacitor",
    "CircuitFile",
    "Component",
    "Expr",
    "Resistor",
    "TsciMissingError",
    "TsciRunner",
]
__all__ += list(_generated_components.__all__)
