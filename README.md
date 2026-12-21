# Taupy

A Python library to interact with Taubi chat files.

## Installation

```bash
pip install taupy
```

For plotting support:
```bash
pip install "taupy[plotting]"
```

## Usage

```python
import taupy

chat = taupy.Chat("path/to/chat")
chat.send("Hello from Python!")
chat.sendFile("document.pdf")
chat.sendPlot()
print(chat.receive())
```
