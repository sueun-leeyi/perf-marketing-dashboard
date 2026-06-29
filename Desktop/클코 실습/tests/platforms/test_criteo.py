from unittest.mock import MagicMock, patch
from datetime import date
from src.platforms.criteo import CriteoPlatform
from src.sheets import AdRow

def make_ad():
    return AdRow(1, "CRITEO", "리타겟팅_캠페인", "다이나믹_그룹", "배너_D안",
                 date(2026, 6, 25), date(2026, 6, 30))

@patch("src.platforms.criteo.requests.post")
@patch("src.platforms.criteo.requests.get")
def test_turn_on_success(mock_get, mock_post):
    # First post call: OAuth token, second post call: status update
    token_response = MagicMock()
    token_response.json.return_value = {"access_token": "test_token"}
    update_response = MagicMock()
    update_response.json.return_value = {"status": "ok"}
    mock_post.side_effect = [token_response, update_response]
    mock_get.return_value.json.return_value = {
        "data": [{"id": "ad_001", "attributes": {"name": "배너_D안"}}]
    }

    platform = CriteoPlatform("client_id", "client_secret")
    result = platform.turn_on(make_ad())
    assert result.success is True

@patch("src.platforms.criteo.requests.post")
@patch("src.platforms.criteo.requests.get")
def test_turn_on_not_found(mock_get, mock_post):
    mock_post.return_value.json.return_value = {"access_token": "test_token"}
    mock_get.return_value.json.return_value = {"data": []}

    platform = CriteoPlatform("client_id", "client_secret")
    result = platform.turn_on(make_ad())
    assert result.success is False

@patch("src.platforms.criteo.requests.post")
@patch("src.platforms.criteo.requests.get")
def test_turn_off_success(mock_get, mock_post):
    token_response = MagicMock()
    token_response.json.return_value = {"access_token": "test_token"}
    update_response = MagicMock()
    update_response.json.return_value = {"status": "ok"}
    mock_post.side_effect = [token_response, update_response]
    mock_get.return_value.json.return_value = {
        "data": [{"id": "ad_001", "attributes": {"name": "배너_D안"}}]
    }

    platform = CriteoPlatform("client_id", "client_secret")
    result = platform.turn_off(make_ad())
    assert result.success is True
