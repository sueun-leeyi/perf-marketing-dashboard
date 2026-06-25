import pytest
from unittest.mock import MagicMock, patch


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


@pytest.fixture
def mock_slack():
    with patch("src.slack.WebClient") as MockWebClient:
        web_client = MagicMock()
        web_client.chat_postMessage.return_value = {"ts": "1234567890.123456"}
        MockWebClient.return_value = web_client
        from src.slack import SlackClient
        client = SlackClient(token="xoxb-test", channel_id="C123")
        yield client, web_client
