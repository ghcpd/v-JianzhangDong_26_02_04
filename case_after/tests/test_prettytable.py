"""Tests for PrettyTable."""

import pytest
from prettytable import PrettyTable, from_csv, from_json


class TestPrettyTable:
    """Test cases for PrettyTable class."""
    
    def test_basic_table(self):
        """Test basic table creation and display."""
        table = PrettyTable()
        table.field_names = ["City", "Population"]
        table.add_row(["Adelaide", 1158259])
        table.add_row(["Brisbane", 1857594])
        
        output = str(table)
        assert "City" in output
        assert "Population" in output
        assert "Adelaide" in output
        assert "Brisbane" in output
        
    def test_empty_table(self):
        """Test empty table creation."""
        table = PrettyTable()
        assert table.field_names == []
        
    def test_field_names_property(self):
        """Test field_names getter and setter."""
        table = PrettyTable()
        field_names = ["Name", "Age", "City"]
        table.field_names = field_names
        assert table.field_names == field_names
        
    def test_add_row(self):
        """Test adding rows to table."""
        table = PrettyTable()
        table.field_names = ["A", "B", "C"]
        table.add_row([1, 2, 3])
        table.add_row([4, 5, 6])
        
        output = str(table)
        assert "1" in output
        assert "4" in output
        
    def test_add_row_wrong_length(self):
        """Test that adding row with wrong length raises ValueError."""
        table = PrettyTable()
        table.field_names = ["A", "B"]
        
        with pytest.raises(ValueError):
            table.add_row([1, 2, 3])
            
    def test_from_csv(self):
        """Test creating table from CSV."""
        # This is a simplified test
        import io
        csv_data = "Name,Age\nAlice,30\nBob,25"
        fp = io.StringIO(csv_data)
        
        table = from_csv(fp)
        assert "Name" in table.field_names
        assert "Age" in table.field_names
        
    def test_from_json(self):
        """Test creating table from JSON."""
        json_data = '[{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]'
        table = from_json(json_data)
        assert len(table.field_names) > 0
        
    def test_table_with_strings(self):
        """Test table with string data."""
        table = PrettyTable()
        table.field_names = ["Name", "Status"]
        table.add_row(["Alice", "Active"])
        table.add_row(["Bob", "Inactive"])
        
        output = str(table)
        assert "Alice" in output
        assert "Active" in output
        
    def test_table_with_mixed_types(self):
        """Test table with mixed data types."""
        table = PrettyTable()
        table.field_names = ["Name", "Age", "Score"]
        table.add_row(["Alice", 30, 95.5])
        table.add_row(["Bob", 25, 87.3])
        
        output = str(table)
        assert "Alice" in output
        assert "30" in output
        assert "95.5" in output


class TestTableFormatting:
    """Test cases for table formatting."""
    
    def test_table_has_borders(self):
        """Test that table output includes borders."""
        table = PrettyTable()
        table.field_names = ["A", "B"]
        table.add_row([1, 2])
        
        output = str(table)
        assert "+" in output
        assert "-" in output
        assert "|" in output
        
    def test_column_alignment(self):
        """Test that columns are properly aligned."""
        table = PrettyTable()
        table.field_names = ["Short", "LongerColumn"]
        table.add_row(["A", "B"])
        
        output = str(table)
        lines = output.split("\n")
        # Check that all lines have consistent length (proper alignment)
        line_lengths = [len(line) for line in lines if line]
        assert len(set(line_lengths)) == 1


def test_import():
    """Test that main classes can be imported."""
    from prettytable import PrettyTable
    assert PrettyTable is not None


def test_version():
    """Test that version can be accessed."""
    import prettytable
    # Version should exist (from setuptools_scm or metadata)
    # We just test that the attribute exists
    assert hasattr(prettytable, '__version__')
