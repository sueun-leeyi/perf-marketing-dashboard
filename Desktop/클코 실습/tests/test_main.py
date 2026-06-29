from unittest.mock import MagicMock, patch
from datetime import date
from src.main import run

@patch("src.main.SupabaseLogger")
@patch("src.main.SheetsClient")
@patch("src.main.SlackClient")
@patch("src.main.get_platform")
@patch("src.main.today_kst", return_value=date(2026, 6, 25))
def test_run_on_mode(mock_today, mock_get_platform, mock_slack, mock_sheets, mock_logger):
    from src.sheets import AdRow
    from src.slack import AdResult
    ad = AdRow(2, "META", "캠페인", "그룹", "소재", date(2026, 6, 25), date(2026, 6, 30))
    mock_sheets.return_value.get_ads_to_turn_on.return_value = [ad]
    mock_platform = MagicMock()
    mock_platform.turn_on.return_value = AdResult(ad_row=ad, success=True)
    mock_get_platform.return_value = mock_platform

    run("on")

    mock_platform.turn_on.assert_called_once_with(ad)
    mock_slack.return_value.post_on_complete.assert_called_once()
    mock_logger.return_value.log_batch.assert_called_once()

@patch("src.main.SupabaseLogger")
@patch("src.main.SheetsClient")
@patch("src.main.SlackClient")
@patch("src.main.get_platform")
@patch("src.main.today_kst", return_value=date(2026, 6, 25))
def test_run_off_mode(mock_today, mock_get_platform, mock_slack, mock_sheets, mock_logger):
    from src.sheets import AdRow
    from src.slack import AdResult
    ad = AdRow(2, "GOOGLE", "캠페인", "그룹", "소재", date(2026, 6, 20), date(2026, 6, 25))
    mock_sheets.return_value.get_ads_to_turn_off.return_value = [ad]
    mock_platform = MagicMock()
    mock_platform.turn_off.return_value = AdResult(ad_row=ad, success=True)
    mock_get_platform.return_value = mock_platform

    run("off")

    mock_platform.turn_off.assert_called_once_with(ad)
    mock_slack.return_value.post_off_complete.assert_called_once()

@patch("src.main.SupabaseLogger")
@patch("src.main.SheetsClient")
@patch("src.main.SlackClient")
@patch("src.main.tomorrow_kst", return_value=date(2026, 6, 26))
@patch("src.main.today_kst", return_value=date(2026, 6, 25))
def test_run_preview_mode(mock_today, mock_tomorrow, mock_slack, mock_sheets, mock_logger):
    mock_sheets.return_value.get_ads_to_turn_off.return_value = []
    mock_sheets.return_value.get_ads_to_turn_on.return_value = []

    run("preview")

    mock_slack.return_value.post_daily_preview.assert_called_once()
