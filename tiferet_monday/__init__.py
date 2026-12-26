"""Tiferet Monday Version and Exports"""

# *** version
__version__ = '1.1.0a2'

# *** exports

# ** app
# Export the main application context and related modules.
# Use a try-except block to avoid import errors on build systems.
try:
    from .contexts.app import MondayApiContext
    from .contexts.board import BoardContext
    from .contexts.item import ItemContext
    from .contexts.user import UserContext
    from .contexts.doc import DocContext
    from .contexts.workspace import WorkspaceContext
    from .repos.core import MondayApiError
except ImportError:
    pass
