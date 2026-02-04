from .prettytable import PrettyTable, from_csv, from_html, from_json

__all__ = ["PrettyTable", "from_csv", "from_html", "from_json"]

try:
    # Python 3.8+
    import importlib.metadata as importlib_metadata
except ImportError:
    # <Python 3.7 and lower
    import importlib_metadata

try:
    __version__ = importlib_metadata.version(__name__)
except Exception:
    # Package not installed, use fallback version
    __version__ = "2.2.0.dev0"
