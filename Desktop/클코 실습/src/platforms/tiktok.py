import os
import requests
from src.platforms.base import AdPlatform
from src.sheets import AdRow
from src.slack import AdResult

BASE_URL = "https://business-api.tiktok.com/open_api/v1.3"

class TikTokPlatform(AdPlatform):
    def __init__(self, access_token: str = None, advertiser_id: str = None):
        self._token = access_token or os.environ["TIKTOK_ACCESS_TOKEN"]
        self._advertiser_id = advertiser_id or os.environ["TIKTOK_ADVERTISER_ID"]
        self._headers = {"Access-Token": self._token}

    def _find_ad_id(self, creative_name: str) -> str | None:
        resp = requests.get(
            f"{BASE_URL}/ad/get/",
            headers=self._headers,
            params={
                "advertiser_id": self._advertiser_id,
                "fields": '["ad_id","ad_name"]',
            }
        ).json()
        for ad in resp.get("data", {}).get("list", []):
            if ad["ad_name"] == creative_name:
                return ad["ad_id"]
        return None

    def _set_status(self, ad_id: str, status: str) -> None:
        requests.post(
            f"{BASE_URL}/ad/status/update/",
            headers=self._headers,
            json={
                "advertiser_id": self._advertiser_id,
                "ad_ids": [ad_id],
                "opt_status": status,
            }
        )

    def turn_on(self, ad: AdRow) -> AdResult:
        ad_id = self._find_ad_id(ad.creative)
        if not ad_id:
            return self._not_found_result(ad, ad.creative)
        self._set_status(ad_id, "ENABLE")
        return AdResult(ad_row=ad, success=True)

    def turn_off(self, ad: AdRow) -> AdResult:
        ad_id = self._find_ad_id(ad.creative)
        if not ad_id:
            return self._not_found_result(ad, ad.creative)
        self._set_status(ad_id, "DISABLE")
        return AdResult(ad_row=ad, success=True)
