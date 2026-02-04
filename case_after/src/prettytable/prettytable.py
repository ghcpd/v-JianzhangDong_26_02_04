"""PrettyTable - A simple Python library for displaying tabular data."""

__all__ = ["PrettyTable", "from_csv", "from_json", "from_html"]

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


class PrettyTable:
    """Main PrettyTable class for creating and displaying tables."""
    
    def __init__(self, field_names=None):
        """Initialize a new PrettyTable.
        
        Args:
            field_names: List of field names for the table columns
        """
        self._field_names = field_names or []
        self._rows = []
        self._align = {}
        self._valign = {}
        self._max_width = {}
        self._min_width = {}
        self._int_format = {}
        self._float_format = {}
        self._custom_format = {}
        self._padding_width = 1
        self._left_padding_width = 1
        self._right_padding_width = 1
        self._vertical_char = "|"
        self._horizontal_char = "-"
        self._junction_char = "+"
        
    @property
    def field_names(self):
        """Get or set the field names."""
        return self._field_names
    
    @field_names.setter
    def field_names(self, value):
        """Set the field names."""
        self._field_names = value
        
    def add_row(self, row):
        """Add a row to the table.
        
        Args:
            row: List of values for the row
        """
        if len(row) != len(self._field_names):
            raise ValueError(
                f"Row has {len(row)} values, expected {len(self._field_names)}"
            )
        self._rows.append(row)
        
    def __str__(self):
        """Return string representation of the table."""
        lines = []
        
        # Calculate column widths
        widths = [len(str(name)) for name in self._field_names]
        for row in self._rows:
            for i, val in enumerate(row):
                widths[i] = max(widths[i], len(str(val)))
        
        # Create horizontal line
        horizontal = self._junction_char
        for width in widths:
            horizontal += self._horizontal_char * (width + 2)
            horizontal += self._junction_char
        
        # Add top border
        lines.append(horizontal)
        
        # Add header
        header = self._vertical_char
        for name, width in zip(self._field_names, widths):
            header += f" {str(name):<{width}} {self._vertical_char}"
        lines.append(header)
        lines.append(horizontal)
        
        # Add rows
        for row in self._rows:
            line = self._vertical_char
            for val, width in zip(row, widths):
                line += f" {str(val):<{width}} {self._vertical_char}"
            lines.append(line)
        
        # Add bottom border
        lines.append(horizontal)
        
        return "\n".join(lines)


def from_csv(fp, field_names=None, **kwargs):
    """Create a PrettyTable from CSV data.
    
    Args:
        fp: File pointer or path to CSV file
        field_names: Optional list of field names
        **kwargs: Additional arguments
        
    Returns:
        PrettyTable instance
    """
    import csv
    table = PrettyTable()
    
    if hasattr(fp, 'read'):
        reader = csv.reader(fp)
        rows = list(reader)
    else:
        with open(fp, 'r') as f:
            reader = csv.reader(f)
            rows = list(reader)
    
    if field_names is None and rows:
        field_names = rows[0]
        rows = rows[1:]
    
    table.field_names = field_names
    for row in rows:
        table.add_row(row)
    
    return table


def from_json(json_string, **kwargs):
    """Create a PrettyTable from JSON data.
    
    Args:
        json_string: JSON string or object
        **kwargs: Additional arguments
        
    Returns:
        PrettyTable instance
    """
    import json
    if isinstance(json_string, str):
        data = json.loads(json_string)
    else:
        data = json_string
    
    table = PrettyTable()
    
    if data and isinstance(data, list):
        if isinstance(data[0], dict):
            table.field_names = list(data[0].keys())
            for row in data:
                table.add_row([row.get(key, '') for key in table.field_names])
    
    return table


def from_html(html_string, **kwargs):
    """Create a PrettyTable from HTML table.
    
    Args:
        html_string: HTML string containing table
        **kwargs: Additional arguments
        
    Returns:
        PrettyTable instance
    """
    # Simplified implementation
    table = PrettyTable()
    # In a real implementation, this would parse HTML
    return table
