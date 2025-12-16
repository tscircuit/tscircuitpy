# tscircuit python

Bootstrap Python bindings for the [tscircuit](https://tscircuit.com) toolchain.
The package builds a `.circuit.tsx` file, runs [`tsci`](https://docs.tscircuit.com/reference/tsci),
and returns the generated Circuit JSON (and optionally PCB SVG) to Python callers.

> This repo is a work in progress, but is an official project of [tscircuit](https://tscircuit.com)

## Quick start

Install the package and the tscircuit CLI:

```bash
pip install tscircuit
npm install -g tscircuit   # or: bun install --global tscircuit
```

Create a board, add a few parts, and render the outputs:

```python
import tscircuit as ts

board = ts.Board(width=20, height=15)
board.add(
    [
        ts.Resistor(name="R1", val="1k", footprint="0805", x=-5),
        ts.Capacitor(name="C1", val="1uF", footprint="0805", x=5),
    ]
)

print(board.render_until_settled())
print(board.get_pcb_svg())
```

The first call initializes `.tscircuit-workdir/project` using `tsci init -y`,
writes a deterministic `src/generated/*.circuit.tsx` file, and runs `tsci build`
to produce `dist/.../circuit.json`. SVG export is produced via `tsci export ... -f pcb-svg`.
