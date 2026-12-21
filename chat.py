import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Union, BinaryIO

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

class Chat:
    def __init__(self, path_to_chat: str):
        self.path = Path(path_to_chat)
        
        # Determine messages file and chat root
        if self.path.is_dir():
            self.root = self.path
            self.messages_file = self.root / "messages.txt"
        elif self.path.suffix == ".txt":
            self.messages_file = self.path
            self.root = self.path.parent
        else:
            raise ValueError("path_to_chat must be a directory or a .txt file")
            
        # Ensure files/folders exist
        if not self.root.exists():
            self.root.mkdir(parents=True, exist_ok=True)
        if not self.messages_file.exists():
            self.messages_file.touch()
        
        # Track the last read line index to allow receiving multiple new messages
        self.last_read_line = 0
        # Start loading from 1 hour before object creation
        self.start_time = datetime.now() - timedelta(hours=1)

    def _get_media_dir(self) -> Path:
        # Logic mirrored from Rust: sanitized chat name + "-media"
        # If it's a folder, we use the folder name. If it's a file, we use the filename without ext.
        if self.path.is_dir():
            name = self.root.name
        else:
            name = self.path.stem
            
        sanitized = "".join([c if c.isalnum() or c in "-_" else "-" for c in name]).strip("-")
        if not sanitized:
            sanitized = "chat"
            
        media_dir = self.root / f"{sanitized}-media"
        media_dir.mkdir(parents=True, exist_ok=True)
        return media_dir

    def _get_timestamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def send(self, content: Union[str, BinaryIO], sender: str = "User"):
        if isinstance(content, str):
            self._append_text(content, sender)
        elif hasattr(content, "read"):
            # It's a file handle
            filename = f"{self._get_timestamp().replace(' ', '_').replace(':', '-')}_upload.bin"
            # If it's a real file, try to get a better name, but we only have the handle here
            # To be safe, we'll just use a timestamped name.
            media_path = self._get_media_dir() / filename
            with open(media_path, "wb") as f:
                f.write(content.read())
            self._append_text(f"FILE:{filename}", sender)
        else:
            raise TypeError("content must be a string or a file-like object")

    def sendFile(self, path_to_file: str, sender: str = "User"):
        file_path = Path(path_to_file)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path_to_file}")
            
        # Timestamp prefix for the stored filename
        ts_prefix = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_")
        stored_name = ts_prefix + file_path.name
        
        media_path = self._get_media_dir() / stored_name
        shutil.copy2(file_path, media_path)
        
        self._append_text(f"FILE:{stored_name}", sender)

    def sendPlot(self, sender: str = "User"):
        if plt is None:
            raise ImportError("matplotlib is required for sendPlot()")
        
        # Get current figure
        fig = plt.gcf()
        ts_prefix = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_")
        filename = f"{ts_prefix}plot.png"
        
        media_path = self._get_media_dir() / filename
        fig.savefig(media_path)
        
        self._append_text(f"FILE:{filename}", sender)

    def _strip_prefix(self, text: str) -> str:
        full_text = text.strip()
        if "]" in full_text and ":" in full_text:
            # Find the first colon after the closing bracket
            bracket_end = full_text.find("]")
            colon_pos = full_text.find(":", bracket_end)
            if colon_pos != -1:
                return full_text[colon_pos + 1:].strip()
        return full_text

    def receive(self) -> list[str]:
        if not self.messages_file.exists() or os.path.getsize(self.messages_file) == 0:
            return []
            
        with open(self.messages_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        if not lines:
            return []

        # Reset if the file was truncated or replaced
        if len(lines) < self.last_read_line:
            self.last_read_line = 0

        # Group all lines into messages to find the correct start indices
        all_msgs = []
        start_idx = 0
        for i in range(len(lines)):
            line = lines[i]
            if i > 0 and line and not (line.startswith("  ") or line.startswith("\t")):
                all_msgs.append((start_idx, "".join(lines[start_idx:i])))
                start_idx = i
        all_msgs.append((start_idx, "".join(lines[start_idx:])))
        
        # Collect only messages that started after our last read position
        # AND are newer than self.start_time
        new_messages = []
        for start_idx, text in all_msgs:
            if start_idx >= self.last_read_line:
                # Parse timestamp from the first line: "[YYYY-MM-DD HH:MM:SS] ..."
                try:
                    if text.startswith("[") and "]" in text:
                        ts_str = text[1:text.find("]")]
                        ts_dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
                        if ts_dt >= self.start_time:
                            new_messages.append(self._strip_prefix(text))
                    else:
                        # If it doesn't match the expected format, we include it to be safe
                        # or if we're already past the initial load phase
                        if self.last_read_line > 0:
                            new_messages.append(self._strip_prefix(text))
                except (ValueError, IndexError):
                    if self.last_read_line > 0:
                        new_messages.append(self._strip_prefix(text))
        
        self.last_read_line = len(lines)
        return new_messages

    def _append_text(self, text: str, sender: str):
        timestamp = self._get_timestamp()
        # Handle multi-line text
        lines = text.splitlines()
        if not lines:
            return
            
        formatted = f"[{timestamp}] {sender}: {lines[0]}"
        for line in lines[1:]:
            formatted += f"\n  {line}"
            
        with open(self.messages_file, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
