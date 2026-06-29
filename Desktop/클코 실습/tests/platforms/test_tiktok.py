from unittest.mock import MagicMock, patch
from datetime import date
from src.platforms.tiktok import TikTokPlatform
from src.sheets import AdRow

def make_ad():
    return AdRow(1, "TIKTOK", "7월프로모션_캠페인", "관심사_그룹", "영상_C안",
                 date(2026, 6, 26), date(2026, 6, 30))

@patch("src.platforms.tiktok.requests.get")
@patch("src.platforms.tiktok.requests.post")
def test_turn_on_success(mock_post, mock_get):
    mock_get.return_value.json.return_value = {
        "data": {"list": [{"ad_id": "999", "ad_name": "영상_C안"}]},
        "code": 0
    }
    mock_post.return_value.json.return_value = {"code": 0}

    platform = TikTokPlatform("token", "adv_123")
    result = platform.turn_on(make_ad())
    assert result.success is True

@patch("src.platforms.tiktok.requests.get")
def test_turn_on_not_found(mock_get):
    mock_get.return_value.json.return_value = {"data": {"list": []}, "code": 0}

    platform = TikTokPlatform("token", "adv_123")
    result = platform.turn_on(make_ad())
    assert result.success is False

@patch("src.platforms.tiktok.requests.get")
@patch("src.platforms.tiktok.requests.post")
def test_turn_off_success(mock_post, mock_get):
    mock_get.return_value.json.return_value = {
        "data": {"list": [{"ad_id": "999", "ad_name": "영상_C안"}]},
        "code": 0
    }
    mock_post.return_value.json.return_value = {"code": 0}

    platform = TikTokPlatform("token", "adv_123")
    result = platform.turn_off(make_ad())
    assert result.success is True
