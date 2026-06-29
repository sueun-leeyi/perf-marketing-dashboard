import os
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.ad import Ad
from src.platforms.base import AdPlatform
from src.sheets import AdRow
from src.slack import AdResult


class MetaPlatform(AdPlatform):
    def __init__(self, access_token: str = None, ad_account_id: str = None):
        token = access_token or os.environ["META_ACCESS_TOKEN"]
        self._account_id = ad_account_id or os.environ["META_AD_ACCOUNT_ID"]
        FacebookAdsApi.init(access_token=token)

    def _find_ad(self, ad: AdRow):
        account = AdAccount(self._account_id)
        ads = account.get_ads(fields=["name", "id", "status"])
        for a in ads:
            if a["name"] == ad.creative:
                return a
        return None

    def turn_on(self, ad: AdRow) -> AdResult:
        found = self._find_ad(ad)
        if not found:
            return self._not_found_result(ad, ad.creative)
        found.api_update(params={"status": Ad.Status.active})
        return AdResult(ad_row=ad, success=True)

    def turn_off(self, ad: AdRow) -> AdResult:
        found = self._find_ad(ad)
        if not found:
            return self._not_found_result(ad, ad.creative)
        found.api_update(params={"status": Ad.Status.paused})
        return AdResult(ad_row=ad, success=True)
