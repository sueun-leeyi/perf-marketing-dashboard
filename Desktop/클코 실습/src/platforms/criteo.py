import os
import requests
from src.platforms.base import AdPlatform
from src.sheets import AdRow
from src.slack import AdResult

BASE_URL = "https://api.criteo.com/2024-07"


class CriteoPlatform(AdPlatform):
    def __init__(self, client_id: str = None, client_secret: str = None):
        self._client_id = client_id or os.environ["CRITEO_CLIENT_ID"]
        self._client_secret = client_secret or os.environ["CRITEO_CLIENT_SECRET"]
        self._token = self._get_token()

    def _get_token(self) -> str:
        resp = requests.post(
            f"{BASE_URL}/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self._client_id,
                "client_secret": self._client_secret,
            }
        )
        return resp.json()["access_token"]

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._token}"}

    def _find_ad_id(self, creative_name: str) -> str | None:
        resp = requests.get(
            f"{BASE_URL}/advertisers/ads",
            headers=self._headers()
        ).json()
        for ad in resp.get("data", []):
            if ad.get("attributes", {}).get("name") == creative_name:
                return ad["id"]
        return None

    def _set_status(self, ad_id: str, enabled: bool) -> None:
        requests.post(
            f"{BASE_URL}/advertisers/ads/{ad_id}",
            headers=self._headers(),
            json={"data": {"attributes": {"isEnabled": enabled}}}
        )

    def turn_on(self, ad: AdRow) -> AdResult:
        ad_id = self._find_ad_id(ad.creative)
        if not ad_id:
            return self._not_found_result(ad, ad.creative)
        self._set_status(ad_id, True)
        return AdResult(ad_row=ad, success=True)

    def turn_off(self, ad: AdRow) -> AdResult:
        ad_id = self._find_ad_id(ad.creative)
        if not ad_id:
            return self._not_found_result(ad, ad.creative)
        self._set_status(ad_id, False)
        return AdResult(ad_row=ad, success=True)
