from datetime import date
from unittest.mock import MagicMock, patch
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
