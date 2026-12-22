# Taubpy  (Experimental)

`taubpy` is an experimental Python library designed to programmatically interact with **Taubi** chat files. It is a prototype for sending messages, uploading files, and posting data visualizations from Python scripts into a local chat filesystem.

By treating a chat as a "rich log" (a text file with embedded media), `taubpy` allows you to create highly visual logs of script execution or AI agent reasoning that can be viewed in the Taubi GUI.

## Installation

```bash
# Placeholder for installation
pip install taubpy
```

If you want to experiment with plotting features:

```bash
pip install "taubpy[plotting]"
```

## Quick Start (Example)

```python
import taubpy
import matplotlib.pyplot as plt

# Initialize a chat (or rich log)
chat = taubpy.Chat("path/to/my_analysis_chat")

# Send a text message
chat.send("Starting experimental data analysis...")

# Upload a file
chat.sendFile("results.csv")

# Send a plot
plt.plot([1, 2, 3], [10, 20, 10])
chat.sendPlot()

# Read responses
last_messages = chat.receive()
for msg in last_messages:
    print(f"New message: {msg}")
```

## Experimental Features

- **Text Messaging**: Basic multi-line text messaging with timestamps.
- **File Uploads**: Posting files into the chat's local media directory.
- **Matplotlib Integration**: Posting active plots as images.
- **Message Retrieval**: Simple fetching of the last messages.

## Taubpy & Taubi: The Experiment

`taubpy` and `taubi` are two sides of the same experiment. While **Taubi** is the GUI viewer, **Taubpy** is the programmatic bridge.

### The Goal: Human-in-the-Loop
The project explores a workflow where:
1. **The Script (`taubpy`)**: Logs progress, findings, and plots into a Taubi rich log.
2. **The GUI (`taubi`)**: Allows a human to monitor the script in real-time and interact with the logs.

## How it Works (Internal Logic)
`taubpy` follows the Taubi backend logic:
- **Messages**: Stored in `messages.txt` as `[YYYY-MM-DD HH:MM:SS] Sender: Message`.
- **Media**: Stored in `<chat-name>-media` folders.
- **Linking**: Uses `FILE:filename` tokens.

##  Credits & Collaboration
This project is a collaboration between a human creator and **Hermes**, an AI agent by Nous Research (powered by google/gemma-4-31B-it).
