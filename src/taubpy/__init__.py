from .chat import Chat
from . import state

def setName(name: str):
    """
    Sets the global username used for posting messages across all chats.

    Parameters
    ----------
    name : str
        The username to be used as the default sender.
    """
    state.GLOBAL_USER = name
