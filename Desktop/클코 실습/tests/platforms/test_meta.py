from unittest.mock import MagicMock, patch
from datetime import date
from src.platforms.meta import MetaPlatform
from src.sheets import AdRow

def make_ad():
    return AdRow(1, "META", "여름세일_캠페인", "리타겟팅_그룹", "배너_A안",
                 date(2026, 6, 25), date(2026, 6, 30))

@patch("src.platforms.meta.AdAccount")
@patch("src.platforms.meta.FacebookAdsApi")
def test_turn_on_success(mock_api, mock_account):
    mock_ad = MagicMock()
    mock_ad.__getitem__ = lambda self, key: "배너_A안" if key == "name" else "123"
    mock_account.return_value.get_ads.return_value = [mock_ad]

    platform = MetaPlatform("token", "act_123")
    result = platform.turn_on(make_ad())

    assert result.success is True
    mock_ad.api_update.assert_called_once()

@patch("src.platforms.meta.AdAccount")
@patch("src.platforms.meta.FacebookAdsApi")
def test_turn_on_not_found(mock_api, mock_account):
    mock_account.return_value.get_ads.return_value = []

    platform = MetaPlatform("token", "act_123")
    result = platform.turn_on(make_ad())

    assert result.success is False
    assert "확인 필요" in result.error

@patch("src.platforms.meta.AdAccount")
@patch("src.platforms.meta.FacebookAdsApi")
def test_turn_off_success(mock_api, mock_account):
    mock_ad = MagicMock()
    mock_ad.__getitem__ = lambda self, key: "배너_A안" if key == "name" else "123"
    mock_account.return_value.get_ads.return_value = [mock_ad]

    platform = MetaPlatform("token", "act_123")
    result = platform.turn_off(make_ad())

    assert result.success is True
    mock_ad.api_update.assert_called_once()
