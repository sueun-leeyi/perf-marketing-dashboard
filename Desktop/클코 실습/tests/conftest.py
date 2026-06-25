import pytest
from unittest.mock import MagicMock, patch


@pytest.fixture
def mock_sheets_client():
    def _make(mock_rows):
        with patch("src.sheets.gspread"), patch("src.sheets.Credentials"):
            from src.sheets import SheetsClient
            client = SheetsClient.__new__(SheetsClient)
            client._rows = mock_rows[1:]
            header = mock_rows[0]
            client._header_map = {name.strip(): i for i, name in enumerate(header)}
            client._ws = MagicMock()
            return client
    return _make
