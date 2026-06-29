import sys
from datetime import datetime
from src.sheets import SheetsClient
from src.slack import SlackClient, AdResult
from src.logger import SupabaseLogger
from src.date_utils import today_kst, tomorrow_kst, KST
from src.platforms.meta import MetaPlatform
from src.platforms.google_ads import GoogleAdsPlatform
from src.platforms.tiktok import TikTokPlatform
from src.platforms.criteo import CriteoPlatform

PLATFORM_MAP = {
    "META": MetaPlatform,
    "GOOGLE": GoogleAdsPlatform,
    "TIKTOK": TikTokPlatform,
    "CRITEO": CriteoPlatform,
}

def get_platform(platform_name: str):
    cls = PLATFORM_MAP.get(platform_name.upper())
    if not cls:
        return None
    return cls()

def run(mode: str) -> None:
    sheets = SheetsClient()
    slack = SlackClient()
    db = SupabaseLogger()
    today = today_kst()
    tomorrow = tomorrow_kst()
    processed_at = datetime.now(KST).strftime("%Y-%m-%d %H:%M")

    if mode == "on":
        ads = sheets.get_ads_to_turn_on(today)
        results = []
        for ad in ads:
            platform = get_platform(ad.platform)
            if not platform:
                results.append(AdResult(ad_row=ad, success=False,
                                        error=f"지원하지 않는 매체: {ad.platform}"))
                continue
            result = platform.turn_on(ad)
            results.append(result)
            status = "ON" if result.success else ("세팅 확인 필요" if "미세팅" in (result.error or "") else f"실패: {result.error}")
            sheets.update_ad_status(ad.row_index, status, processed_at)
        db.log_batch("on", results)
        slack.post_on_complete(ads, results)

    elif mode == "off":
        ads = sheets.get_ads_to_turn_off(today)
        results = []
        for ad in ads:
            platform = get_platform(ad.platform)
            if not platform:
                results.append(AdResult(ad_row=ad, success=False,
                                        error=f"지원하지 않는 매체: {ad.platform}"))
                continue
            result = platform.turn_off(ad)
            results.append(result)
            status = "OFF" if result.success else ("세팅 확인 필요" if "미세팅" in (result.error or "") else f"실패: {result.error}")
            sheets.update_ad_status(ad.row_index, status, processed_at)
        db.log_batch("off", results)
        slack.post_off_complete(ads, results)

    elif mode == "preview":
        off_today = sheets.get_ads_to_turn_off(today)
        on_tomorrow = sheets.get_ads_to_turn_on(tomorrow)
        slack.post_daily_preview(off_today, on_tomorrow)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    run(mode)
