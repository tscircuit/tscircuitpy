from pathlib import Path

import tscircuit as ts
from tscircuit._runner import TsciRunner


def test_resistor_convenience_props():
    resistor = ts.Resistor(val="1k", x=5, name="R1")
    tsx = resistor.to_tsx()
    assert "resistance=\"1k\"" in tsx
    assert "pcbX={5}" in tsx


def test_capacitor_convenience_props():
    capacitor = ts.Capacitor(val="1uF", x=-5)
    tsx = capacitor.to_tsx()
    assert "capacitance=\"1uF\"" in tsx
    assert "pcbX={-5}" in tsx


def test_board_renders_children():
    board = ts.Board(width=20, height=10)
    board.add([ts.Resistor(val="10k"), ts.Capacitor(val="1uF")])
    tsx = board.to_tsx()
    assert tsx.startswith("<board width={20} height={10}>")
    assert "<resistor" in tsx and "<capacitor" in tsx


def test_dist_mapping_rule():
    runner = TsciRunner()
    dist_path = runner._dist_json_path(Path("src/generated/example.circuit.tsx"))
    assert dist_path.as_posix().endswith("dist/src/generated/example/circuit.json")
