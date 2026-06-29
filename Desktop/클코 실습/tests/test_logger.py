from unittest.mock import MagicMock, patch
from datetime import date
from src.logger import SupabaseLogger
from src.sheets import AdRow
from src.slack import AdResult


def make_result(success=True, platform="META"):
    ad = AdRow(1, platform, "캠페인", "그룹", "소재명", date(2026, 6, 25), date(2026, 6, 30))
    return AdResult(ad_row=ad, success=success, error=None if success else "미세팅")


@patch("src.logger.create_client")
def test_log_success(mock_create):
    mock_table = MagicMock()
    mock_create.return_value.table.return_value = mock_table
    mock_table.insert.return_value.execute.return_value = MagicMock()

    logger = SupabaseLogger("https://x.supabase.co", "key")
    logger.log("on", make_result(success=True))

    mock_table.insert.assert_called_once()
    call_args = mock_table.insert.call_args[0][0]
    assert call_args["mode"] == "on"
    assert call_args["platform"] == "META"
    assert call_args["success"] is True


@patch("src.logger.create_client")
def test_log_failure_includes_error(mock_create):
    mock_table = MagicMock()
    mock_create.return_value.table.return_value = mock_table
    mock_table.insert.return_value.execute.return_value = MagicMock()

    logger = SupabaseLogger("https://x.supabase.co", "key")
    logger.log("on", make_result(success=False))

    call_args = mock_table.insert.call_args[0][0]
    assert call_args["success"] is False
    assert call_args["error_msg"] == "미세팅"


@patch("src.logger.create_client")
def test_log_batch(mock_create):
    mock_table = MagicMock()
    mock_create.return_value.table.return_value = mock_table
    mock_table.insert.return_value.execute.return_value = MagicMock()

    logger = SupabaseLogger("https://x.supabase.co", "key")
    results = [make_result(True, "META"), make_result(False, "GOOGLE")]
    logger.log_batch("off", results)

    assert mock_table.insert.call_count == 1
    rows = mock_table.insert.call_args[0][0]
    assert len(rows) == 2
