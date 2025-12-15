# tscircuit python

tscircuit Python package, allows a seamless passthrough to all tscircuit features from Python.

> This repo is a work in progress, but is an official project of [tscircuit](https://tscircuit.com)

## Why use Python with tscircuit?

tscircuit implements the massive [Circuit JSON specification](https://github.com/tscircuit/circuit-json), has
an autorouter, autoplacement and more. This library allows accessing all the tscircuit features using RPC calls
and WASM builds. The [tscircuit framework specification](https://github.com/tscircuit/props) is not intended to be
Typescript-specific, which makes the Python bindings feel completely natural.

tscircuit dev tools such as `tsci` are designed to work with python tscircuit code. In addition, you can use any
component from the tscircuit registry, and importers from things like JLCPCB.


## Installation

```bash
pip install tscircuit
```

## Usage

```python
import tscircuit
```
