from datetime import date
from unittest.mock import MagicMock
import pytest
from src.sheets import SheetsClient, AdRow

MOCK_ROWS = [
    # headers row (index 0)
    ["NO", "시작일", "종료일", "국가", "프로모션 종류", "매체", "캠페인", "광고그룹", "소재",
     "", "", "", "", "", "", "", "", "", "라이브 일자", "", "", "", ""],
    # data row 1: META, live 260625, end 260630
    ["1", "260601", "260630", "KR", "여름세일", "META", "여름세일_캠페인", "리타겟팅_그룹", "배너_A안",
     "", "", "", "", "", "", "", "", "", "260625", "", "", "", ""],
    # data row 2: GOOGLE, live 260626, end 260630
    ["2", "260601", "260630", "KR", "여름세일", "GOOGLE", "여름세일_캠페인", "검색_그룹", "텍스트_B안",
     "", "", "", "", "", "", "", "", "", "260626", "", "", "", ""],
]

MOCK_ROWS_WITH_STATUS = [
    # headers row (index 0) — 자동화 상태, 마지막 처리 시각 컬럼 포함
    ["NO", "매체", "캠페인", "광고그룹", "소재", "라이브 일자", "종료일", "자동화 상태", "마지막 처리 시각"],
    ["1", "META", "여름세일_캠페인", "리타겟팅_그룹", "배너_A안", "260625", "260630", "", ""],
]


def test_get_ads_to_turn_on_filters_by_live_date(mock_sheets_client):
    client = mock_sheets_client(MOCK_ROWS)
    result = client.get_ads_to_turn_on(date(2026, 6, 25))
    assert len(result) == 1
    assert result[0].platform == "META"
    assert result[0].creative == "배너_A안"

def test_get_ads_to_turn_off_filters_by_end_date(mock_sheets_client):
    client = mock_sheets_client(MOCK_ROWS)
    result = client.get_ads_to_turn_off(date(2026, 6, 30))
    assert len(result) == 2

def test_get_ads_to_turn_on_empty_when_no_match(mock_sheets_client):
    client = mock_sheets_client(MOCK_ROWS)
    result = client.get_ads_to_turn_on(date(2026, 7, 1))
    assert result == []

def test_update_ad_status_calls_update_cell(mock_sheets_client):
    client = mock_sheets_client(MOCK_ROWS_WITH_STATUS)
    client.update_ad_status(2, "ON", "2026-06-25 10:00:00")
    assert client._ws.update_cell.call_count == 2
    status_col_idx = MOCK_ROWS_WITH_STATUS[0].index("자동화 상태") + 1
    time_col_idx = MOCK_ROWS_WITH_STATUS[0].index("마지막 처리 시각") + 1
    client._ws.update_cell.assert_any_call(2, status_col_idx, "ON")
    client._ws.update_cell.assert_any_call(2, time_col_idx, "2026-06-25 10:00:00")

def test_update_ad_status_raises_key_error_when_column_missing(mock_sheets_client):
    client = mock_sheets_client(MOCK_ROWS)  # 자동화 상태 컬럼 없음
    with pytest.raises(KeyError):
        client.update_ad_status(2, "ON", "2026-06-25 10:00:00")
