import os
import json
from dataclasses import dataclass
from datetime import date
import gspread
from google.oauth2.service_account import Credentials
from src.date_utils import parse_yymmdd

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


@dataclass
class AdRow:
    row_index: int      # 시트의 실제 행 번호 (1-based, 헤더 제외)
    platform: str       # META / GOOGLE / TIKTOK / CRITEO
    campaign: str
    ad_group: str
    creative: str
    live_date: date | None
    end_date: date | None


class SheetsClient:
    def __init__(self, spreadsheet_id: str = None, worksheet_name: str = "Sheet1"):
        spreadsheet_id = spreadsheet_id or os.environ["SPREADSHEET_ID"]
        creds_json = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])
        creds = Credentials.from_service_account_info(creds_json, scopes=SCOPES)
        gc = gspread.authorize(creds)
        self._ws = gc.open_by_key(spreadsheet_id).worksheet(worksheet_name)
        self._rows: list[list] = []
        self._header_map: dict[str, int] = {}
        self._load()

    def _load(self):
        all_rows = self._ws.get_all_values()
        if not all_rows:
            return
        header = all_rows[0]
        self._header_map = {name.strip(): i for i, name in enumerate(header)}
        self._rows = all_rows[1:]  # 헤더 제외

    def get_ads_to_turn_on(self, target_date: date) -> list[AdRow]:
        result = []
        for i, row in enumerate(self._rows):
            live = parse_yymmdd(self._cell(row, "라이브 일자"))
            if live == target_date:
                result.append(self._to_ad_row(i + 2, row))  # +2: 헤더(1) + 0-based
        return result

    def get_ads_to_turn_off(self, target_date: date) -> list[AdRow]:
        result = []
        for i, row in enumerate(self._rows):
            end = parse_yymmdd(self._cell(row, "종료일"))
            if end == target_date:
                result.append(self._to_ad_row(i + 2, row))
        return result

    def update_ad_status(self, row_index: int, status: str, processed_at: str) -> None:
        if "자동화 상태" not in self._header_map:
            raise KeyError("'자동화 상태' 컬럼이 시트에 없습니다.")
        if "마지막 처리 시각" not in self._header_map:
            raise KeyError("'마지막 처리 시각' 컬럼이 시트에 없습니다.")
        status_col = self._header_map["자동화 상태"]
        time_col = self._header_map["마지막 처리 시각"]
        self._ws.update_cell(row_index, status_col + 1, status)
        self._ws.update_cell(row_index, time_col + 1, processed_at)

    def _cell(self, row: list, col_name: str) -> str:
        idx = self._header_map.get(col_name)
        if idx is None or idx >= len(row):
            return ""
        return row[idx]

    def _to_ad_row(self, row_index: int, row: list) -> AdRow:
        return AdRow(
            row_index=row_index,
            platform=self._cell(row, "매체").strip().upper(),
            campaign=self._cell(row, "캠페인").strip(),
            ad_group=self._cell(row, "광고그룹").strip(),
            creative=self._cell(row, "소재").strip(),
            live_date=parse_yymmdd(self._cell(row, "라이브 일자")),
            end_date=parse_yymmdd(self._cell(row, "종료일")),
        )
