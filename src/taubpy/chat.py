"""
The taubpy library provides a Pythonic interface to Taubi chat files.

It allows users to read and write to chat logs that follow the rich log
text format ([Timestamp] Sender: Message), handling multi-line messages,
media uploads, and timestamp generation.
"""
import os
import shutil
import socket
import random
import string
from datetime import datetime, timedelta
from pathlib import Path
from typing import Union, BinaryIO, List

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

from . import state

class Chat:
    """
    A class to interact with a Taubi chat file or rich log on the local filesystem.

    IMPLEMENTATION NOTE:
    To prevent filename collisions when multiple files are sent within the same second
    (especially via sendPlot()), all uploaded media files are appended with a 
    random 4-char alphanumeric suffix. This ensures that rapid-fire uploads 
    don't overwrite each other.

    Provides methods to send messages, upload files, and receive recent activity
    from a chat stored as a text file or directory.

    Attributes
    ----------
    path : Path
        The original path provided to the constructor.
    root : Path
        The root directory of the chat.
    messages_file : Path
        The path to the actual messages.txt file.
    last_read_line : int
        Index of the last read line to avoid duplicating messages on receive.
    start_time : datetime
        The timestamp from which messages should be loaded on the first receive call.
    user_name : str or None
        Per-chat override for the sender username.
    """

    def __init__(self, path_to_chat: str, ensure_exists: bool = False):
    """
    Initializes a Chat instance.

    Parameters
    ----------
    path_to_chat : str
        The path to the chat. Can be a directory (where it looks for 'messages.txt')
        or a direct path to a .txt file.
    ensure_exists : bool, optional
        If True, creates the root directory and messages.txt if they are missing.
        If False (default), raises FileNotFoundError if they don't exist.
    """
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
            
        # Ensure files/folders exist or raise exception if requested
        if not self.root.exists():
            if not ensure_exists:
                raise FileNotFoundError(f"Chat root directory does not exist: {self.root}")
            self.root.mkdir(parents=True, exist_ok=True)
        if not self.messages_file.exists():
            if not ensure_exists:
                raise FileNotFoundError(f"Chat message file does not exist: {self.messages_file}")
            self.messages_file.touch()
        
        # Track the last read line index to allow receiving multiple new messages
        self.last_read_line = 0
        # Start loading from 1 hour before object creation
        self.start_time = datetime.now() - timedelta(hours=1)
        self.user_name = None

    def setName(self, name: str):
        """
        Sets a specific username for this chat instance.
        
        This override takes precedence over the global taubpy.setName() setting.

        Parameters
        ----------
        name : str
            The username to use for this chat.
        """
        self.user_name = name

    def _get_effective_sender(self, sender_override: str = None) -> str:
        """
        Determines the sender name to be used for a post, following a specific priority.
        
        Priority:
        1. Explicit sender override passed to the send method.
        2. Per-chat username set via Chat.setName().
        3. Global username set via taubpy.setName().
        4. Default "User".
        
        The result is always formatted as 'username@hostname'.

        Parameters
        ----------
        sender_override : str, optional
            An explicit sender name to use for a single call.

        Returns
        -------
        str
            The formatted sender name (e.g., 'Alice@my-laptop').
        """
        user = sender_override or self.user_name or state.GLOBAL_USER or "User"
        hostname = socket.gethostname()
        return f"{user}@{hostname}"

    def _get_media_dir(self) -> Path:
        """
        Determines and ensures the existence of the media directory for the chat.

        Returns
        -------
        Path
            The path to the media directory.
        """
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
        """
        Returns the current system time formatted for Taubi chat files.

        Returns
        -------
        str
            Timestamp string in format 'YYYY-MM-DD HH:MM:SS'.
        """
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _generate_suffix(self, length: int = 4) -> str:
        """Generates a random alphanumeric suffix to prevent filename collisions."""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    def send(self, content: Union[str, BinaryIO], sender: str = None):
        """
        Sends a message (text or file) to the chat.

        Parameters
        ----------
        content : Union[str, BinaryIO]
            The content to send. A string for text messages, or a binary file-like 
            object (e.g., open(file, 'rb')) for file uploads.
        sender : str, optional
            Explicit sender name to use for this message. If None, the effective 
            sender (per-chat or global) is used.

        Raises
        ------
        TypeError
            If content is neither a string nor a binary file-like object.
        """
        if isinstance(content, str):
            self._append_text(content, sender)
        elif hasattr(content, "read"):
            # It's a file handle. Keep the original extension (and stem)
            # when the handle exposes its file name, so taubi can display
            # the upload like a regular file instead of an opaque .bin.
            source_name = getattr(content, "name", "")
            if isinstance(source_name, (str, os.PathLike)) and str(source_name):
                stem = Path(source_name).stem or "upload"
                suffix = Path(source_name).suffix or ".bin"
            else:
                stem, suffix = "upload", ".bin"
            ts_prefix = self._get_timestamp().replace(" ", "_").replace(":", "-") + "_"
            filename = f"{ts_prefix}{stem}_{self._generate_suffix()}{suffix}"
            media_path = self._get_media_dir() / filename
            with open(media_path, "wb") as f:
                f.write(content.read())
            self._append_text(f"FILE:{filename}", sender)
        else:
            raise TypeError("content must be a string or a file-like object")

    def sendFile(self, path_to_file: str, sender: str = None):
        """
        Uploads a file from the local filesystem to the chat's media directory.

        Parameters
        ----------
        path_to_file : str
            Absolute path to the file to be uploaded.
        sender : str, optional
            Explicit sender name to use for this message.

        Raises
        ------
        FileNotFoundError
            If the specified file does not exist.
        """
        file_path = Path(path_to_file)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path_to_file}")
            
        ts_prefix = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_")
        stored_name = f"{ts_prefix}{file_path.stem}_{self._generate_suffix()}{file_path.suffix}"
        
        media_path = self._get_media_dir() / stored_name
        shutil.copy2(file_path, media_path)
        
        self._append_text(f"FILE:{stored_name}", sender)

    def sendPlot(self, sender: str = None):
        """
        Saves the current active Matplotlib figure as an image and posts it to the chat.
        Defaults to PDF, but uses JPG for large colormaps (>1000 elements) to prevent file size explosion.

        Parameters
        ----------
        sender : str, optional
            Explicit sender name to use for this message.

        Raises
        ------
        ImportError
            If matplotlib is not installed.
        """
        if plt is None:
            raise ImportError("matplotlib is required for sendPlot()")
        
        fig = plt.gcf()
        
        # Check for large colormaps to avoid PDF size explosion
        is_large = False
        for ax in fig.get_axes():
            for col in ax.collections:
                if type(col).__name__ == 'QuadMesh':
                    try:
                        if col.get_array().size > 1000:
                            is_large = True
                            break
                    except Exception:
                        pass
            if is_large:
                break
        
        ext = ".jpg" if is_large else ".pdf"
        ts_prefix = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_")
        filename = f"{ts_prefix}plot_{self._generate_suffix()}{ext}"
        
        media_path = self._get_media_dir() / filename
        fig.savefig(media_path)
        
        self._append_text(f"FILE:{filename}", sender)

    def _strip_prefix(self, text: str) -> str:
        """
        Removes the [timestamp] Sender: prefix from a chat line.

        Parameters
        ----------
        text : str
            The raw line from the chat file.

        Returns
        -------
        str
            The content of the message without the prefix.
        """
        full_text = text.strip()
        if "]" in full_text and ":" in full_text:
            bracket_end = full_text.find("]")
            colon_pos = full_text.find(":", bracket_end)
            if colon_pos != -1:
                return full_text[colon_pos + 1:].strip()
        return full_text

    def receive(self) -> List[str]:
        """
        Retrieves new messages since the last call to receive() or since 
        the Chat object was created (minus one hour).

        Returns
        -------
        List[str]
            A list of messages, stripped of their metadata prefixes.
        """
        if not self.messages_file.exists() or os.path.getsize(self.messages_file) == 0:
            return []
            
        with open(self.messages_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        if not lines:
            return []

        if len(lines) < self.last_read_line:
            self.last_read_line = 0

        all_msgs = []
        start_idx = 0
        for i in range(len(lines)):
            line = lines[i]
            if i > 0 and line and not (line.startswith("  ") or line.startswith("\t")):
                all_msgs.append((start_idx, "".join(lines[start_idx:i])))
                start_idx = i
        all_msgs.append((start_idx, "".join(lines[start_idx:])))
        
        new_messages = []
        for start_idx, text in all_msgs:
            if start_idx >= self.last_read_line:
                try:
                    if text.startswith("[") and "]" in text:
                        ts_str = text[1:text.find("]")]
                        ts_dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
                        if ts_dt >= self.start_time:
                            new_messages.append(self._strip_prefix(text))
                    else:
                        if self.last_read_line > 0:
                            new_messages.append(self._strip_prefix(text))
                except (ValueError, IndexError):
                    if self.last_read_line > 0:
                        new_messages.append(self._strip_prefix(text))
        
        self.last_read_line = len(lines)
        return new_messages

    def _append_text(self, text: str, sender_override: str = None):
        """
        Writes a formatted message line to the chat file.

        Parameters
        ----------
        text : str
            The message content to append.
        sender_override : str, optional
            Explicit sender name to use.
        """
        timestamp = self._get_timestamp()
        sender = self._get_effective_sender(sender_override)
        
        lines = text.splitlines()
        if not lines:
            return
            
        formatted = f"[{timestamp}] {sender}: {lines[0]}"
        for line in lines[1:]:
            formatted += f"\n  {line}"
            
        with open(self.messages_file, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")