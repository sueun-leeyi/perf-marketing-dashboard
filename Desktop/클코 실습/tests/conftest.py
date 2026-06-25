import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_sheets_client():
    def _make(mock_rows):
        from src.sheets import SheetsClient
        client = SheetsClient.__new__(SheetsClient)
        client._rows = mock_rows[1:]
        header = mock_rows[0]
        client._header_map = {name.strip(): i for i, name in enumerate(header)}
        client._ws = MagicMock()
        return client
    return _make
