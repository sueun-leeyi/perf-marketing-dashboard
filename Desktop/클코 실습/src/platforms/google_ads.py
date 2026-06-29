import os
from src.platforms.base import AdPlatform
from src.sheets import AdRow
from src.slack import AdResult

# Lazy import sentinel — allows patching in tests even when the real library
# fails to import on Python 3.14 (protobuf metaclass incompatibility).
try:
    from google.ads.googleads.client import GoogleAdsClient  # type: ignore
except Exception:  # pragma: no cover
    GoogleAdsClient = None  # type: ignore


class GoogleAdsPlatform(AdPlatform):
    def __init__(self, customer_id: str = None):
        self._customer_id = customer_id or os.environ["GOOGLE_ADS_LOGIN_CUSTOMER_ID"]
        self._client = GoogleAdsClient.load_from_dict({
            "developer_token": os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"],
            "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
            "client_secret": os.environ["GOOGLE_ADS_CLIENT_SECRET"],
            "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
            "login_customer_id": self._customer_id,
            "use_proto_plus": True,
        })

    def _find_ad(self, ad: AdRow):
        service = self._client.get_service("GoogleAdsService")
        query = f"""
            SELECT ad_group_ad.ad.name, ad_group_ad.resource_name
            FROM ad_group_ad
            WHERE ad_group_ad.ad.name = '{ad.creative}'
            AND ad_group.name = '{ad.ad_group}'
        """
        rows = list(service.search(customer_id=self._customer_id, query=query))
        return rows[0] if rows else None

    def _set_status(self, resource_name: str, status_enum) -> None:
        service = self._client.get_service("AdGroupAdService")
        operation = self._client.get_type("AdGroupAdOperation")
        operation.update.resource_name = resource_name
        operation.update.status = status_enum
        operation.update_mask.paths.append("status")
        service.mutate_ad_group_ads(customer_id=self._customer_id, operations=[operation])

    def turn_on(self, ad: AdRow) -> AdResult:
        row = self._find_ad(ad)
        if not row:
            return self._not_found_result(ad, ad.creative)
        enum = self._client.enums.AdGroupAdStatusEnum.ENABLED
        self._set_status(row.ad_group_ad.resource_name, enum)
        return AdResult(ad_row=ad, success=True)

    def turn_off(self, ad: AdRow) -> AdResult:
        row = self._find_ad(ad)
        if not row:
            return self._not_found_result(ad, ad.creative)
        enum = self._client.enums.AdGroupAdStatusEnum.PAUSED
        self._set_status(row.ad_group_ad.resource_name, enum)
        return AdResult(ad_row=ad, success=True)
