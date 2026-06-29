from unittest.mock import MagicMock, patch
from datetime import date
from src.platforms.google_ads import GoogleAdsPlatform
from src.sheets import AdRow


def make_ad():
    return AdRow(1, "GOOGLE", "여름세일_캠페인", "검색_그룹", "텍스트_B안",
                 date(2026, 6, 25), date(2026, 6, 30))


@patch("src.platforms.google_ads.GoogleAdsClient")
def test_turn_on_success(MockClient):
    mock_service = MagicMock()
    mock_row = MagicMock()
    mock_row.ad_group_ad.ad.name = "텍스트_B안"
    mock_row.ad_group_ad.resource_name = "customers/123/adGroupAds/456~789"
    mock_service.search.return_value = [mock_row]
    MockClient.load_from_dict.return_value.get_service.return_value = mock_service

    platform = GoogleAdsPlatform.__new__(GoogleAdsPlatform)
    platform._client = MockClient.load_from_dict.return_value
    platform._customer_id = "1234567890"
    result = platform.turn_on(make_ad())

    assert result.success is True


@patch("src.platforms.google_ads.GoogleAdsClient")
def test_turn_on_not_found(MockClient):
    mock_service = MagicMock()
    mock_service.search.return_value = []
    MockClient.load_from_dict.return_value.get_service.return_value = mock_service

    platform = GoogleAdsPlatform.__new__(GoogleAdsPlatform)
    platform._client = MockClient.load_from_dict.return_value
    platform._customer_id = "1234567890"
    result = platform.turn_on(make_ad())

    assert result.success is False


@patch("src.platforms.google_ads.GoogleAdsClient")
def test_turn_off_success(MockClient):
    mock_service = MagicMock()
    mock_row = MagicMock()
    mock_row.ad_group_ad.ad.name = "텍스트_B안"
    mock_row.ad_group_ad.resource_name = "customers/123/adGroupAds/456~789"
    mock_service.search.return_value = [mock_row]
    MockClient.load_from_dict.return_value.get_service.return_value = mock_service

    platform = GoogleAdsPlatform.__new__(GoogleAdsPlatform)
    platform._client = MockClient.load_from_dict.return_value
    platform._customer_id = "1234567890"
    result = platform.turn_off(make_ad())

    assert result.success is True
