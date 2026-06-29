import os
from datetime import datetime, timezone, timedelta
from supabase import create_client, Client
from src.sheets import AdRow
from src.slack import AdResult

KST = timezone(timedelta(hours=9))


class SupabaseLogger:
    def __init__(self, url: str = None, key: str = None):
        url = url or os.environ["SUPABASE_URL"]
        key = key or os.environ["SUPABASE_ANON_KEY"]
        self._client: Client = create_client(url, key)

    def _to_record(self, mode: str, result: AdResult) -> dict:
        ad = result.ad_row
        return {
            "executed_at": datetime.now(KST).isoformat(),
            "mode": mode,
            "platform": ad.platform,
            "campaign": ad.campaign,
            "ad_group": ad.ad_group,
            "creative": ad.creative,
            "success": result.success,
            "error_msg": result.error,
            "row_index": ad.row_index,
        }

    def log(self, mode: str, result: AdResult) -> None:
        self._client.table("ad_logs").insert(self._to_record(mode, result)).execute()

    def log_batch(self, mode: str, results: list[AdResult]) -> None:
        records = [self._to_record(mode, r) for r in results]
        self._client.table("ad_logs").insert(records).execute()
