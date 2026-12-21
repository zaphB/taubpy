# Taupy 🐍

`taupy` is a lightweight Python library designed to programmatically interact with **Taubi** chat files. It allows you to send messages, upload files, and post data visualizations from Python scripts directly into a chat that can be viewed and managed using the Taubi GUI.

## Installation

You can install `taupy` via pip (placeholder URL/repo):

```bash
pip install taupy
```

If you want to use the plotting features (e.g., sending Matplotlib graphs), install the plotting extra:

```bash
pip install "taupy[plotting]"
```

## Quick Start

```python
import taupy
import matplotlib.pyplot as plt

# Initialize a chat by pointing to the chat folder or the messages.txt file
chat = taupy.Chat("path/to/my_analysis_chat")

# Send a simple text message
chat.send("Starting data analysis...")

# Upload a resulting CSV or report
chat.sendFile("results.csv")

# Send a plot directly from matplotlib
plt.plot([1, 2, 3], [10, 20, 10])
plt.title("Analysis Trend")
chat.sendPlot()

# Check the last response/message in the chat
last_messages = chat.receive()
for msg in last_messages:
    print(f"New message: {msg}")
```

## Features

- **Text Messaging**: Send multi-line text messages with automatic timestamping.
- **File Uploads**: Send files via file paths or raw file handles. Files are mirrored into the chat's local media directory.
- **Matplotlib Integration**: Directly post the current active plot as an image into the chat.
- **Message Retrieval**: Easily fetch the last message in the chat, stripping away metadata for clean text processing.

## Taupy & Taubi: The Synergy

`taupy` and `taubi` are two sides of the same coin. While **Taubi** is a beautiful desktop GUI for chatting and organizing files, **Taupy** is the programmatic bridge to that ecosystem.

### How to use them together:
The best way to use them is as a **Human-in-the-Loop** workflow:
1. **The Script (`taupy`)**: Create a Python script that performs automated tasks, runs AI agents, or analyzes data. Let the script "log" its progress, findings, and plots into a Taubi chat.
2. **The GUI (`taubi`)**: Open the same chat folder in the Taubi app. You can now monitor your script's progress in real-time, review the generated plots, and even "reply" to the script by typing in the GUI (which the script can then read via `chat.receive()`).

This turns a standard log file into an interactive, rich-media conversation.

## How it Works
`taupy` operates directly on the filesystem, mirroring the logic of the Taubi backend:
- **Messages**: All communication is stored in a plain text file (`messages.txt`). Each entry follows a strict format: `[YYYY-MM-DD HH:MM:SS] Sender: Message`.
- **Media**: Any file sent via `sendFile` or `sendPlot` is stored in a dedicated folder named `<chat-name>-media`. 
- **Linking**: In the `messages.txt` file, files are represented by a special `FILE:filename` token, which the Taubi GUI recognizes to render file bubbles or image previews.

## 🤝 Credits & Collaboration
This project is a collaborative effort between the vision and guiding hand of the human creator and **Hermes**, an AI agent developed by Nous Research.

- **The User** provided the concept, the core requirements, the final verification, and the overall direction.
- **Hermes** handled the technical architecture, the implementation in Rust and Python, debugging, and the automation of the build and release pipelines.

