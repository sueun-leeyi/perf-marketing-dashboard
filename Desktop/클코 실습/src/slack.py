import os
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from src.sheets import AdRow

KST = timezone(timedelta(hours=9))


@dataclass
class AdResult:
    ad_row: AdRow
    success: bool
    error: str | None = None


class SlackClient:
    def __init__(self, token: str | None = None, channel_id: str | None = None):
        self._client = WebClient(token=token or os.environ["SLACK_BOT_TOKEN"])
        self._channel = channel_id or os.environ["SLACK_CHANNEL_ID"]

    def _now_kst(self) -> str:
        return datetime.now(KST).strftime("%Y-%m-%d %H:%M")

    def _post(self, text: str, thread_ts: str = None) -> str:
        kwargs = {"channel": self._channel, "text": text}
        if thread_ts:
            kwargs["thread_ts"] = thread_ts
        try:
            resp = self._client.chat_postMessage(**kwargs)
            return resp["ts"]
        except SlackApiError as e:
            print(f"[SlackClient] SlackApiError: {e.response['error']}")
            raise

    def _format_result_lines(self, results: list[AdResult]) -> str:
        lines = []
        for r in results:
            mark = "✓" if r.success else "⚠️"
            if r.success:
                action = "완료"
            else:
                action = r.error if r.error else "미세팅 또는 소재명 불일치 — 확인 필요"
            line = f"• [{r.ad_row.platform}] {r.ad_row.creative} → {action} {mark}"
            lines.append(line)
        success = sum(1 for r in results if r.success)
        lines.append(f"\n총 {len(results)}건 중 {success}건 성공, {len(results) - success}건 실패")
        return "\n".join(lines)

    def post_on_complete(self, ads: list[AdRow], results: list[AdResult]) -> None:
        ts = self._post(f"✅ 광고 ON 완료 ({self._now_kst()})")
        self._post(self._format_result_lines(results), thread_ts=ts)

    def post_off_complete(self, ads: list[AdRow], results: list[AdResult]) -> None:
        ts = self._post(f"✅ 광고 OFF 완료 ({self._now_kst()})")
        self._post(self._format_result_lines(results), thread_ts=ts)

    def post_daily_preview(self, off_today: list[AdRow], on_tomorrow: list[AdRow]) -> None:
        today_str = datetime.now(KST).strftime("%Y-%m-%d")
        ts = self._post(f"📋 오늘의 광고 일정 ({today_str})")
        lines = []
        if off_today:
            lines.append("🔴 오늘 23:30 OFF 예정")
            for ad in off_today:
                lines.append(f"• [{ad.platform}] {ad.campaign} > {ad.ad_group} > {ad.creative}")
        if on_tomorrow:
            lines.append("\n🟢 내일 00:00 ON 예정")
            for ad in on_tomorrow:
                lines.append(f"• [{ad.platform}] {ad.campaign} > {ad.ad_group} > {ad.creative}")
        if not lines:
            self._post("오늘 예정된 광고 일정이 없습니다.", thread_ts=ts)
        else:
            self._post("\n".join(lines), thread_ts=ts)

    def post_error(self, message: str) -> None:
        self._post(f"🚨 자동화 오류\n{message}")
