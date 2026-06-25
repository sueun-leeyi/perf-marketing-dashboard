import pytest
from unittest.mock import MagicMock, patch
from datetime import date
from src.slack import SlackClient, AdResult
from src.sheets import AdRow


def make_ad_row(platform="META", creative="배너_A"):
    return AdRow(1, platform, "캠페인", "광고그룹", creative,
                 date(2026, 6, 25), date(2026, 6, 30))


def test_post_on_complete_sends_main_then_thread(mock_slack):
    client, web_client = mock_slack
    ads = [make_ad_row("META", "배너_A"), make_ad_row("GOOGLE", "텍스트_B")]
    results = [
        AdResult(ads[0], success=True, error=None),
        AdResult(ads[1], success=False, error="소재명 불일치"),
    ]
    client.post_on_complete(ads, results)
    # 메인 메시지 1회, 스레드 댓글 1회
    assert web_client.chat_postMessage.call_count == 2


def test_post_off_complete_sends_main_then_thread(mock_slack):
    client, web_client = mock_slack
    ads = [make_ad_row("META", "배너_A")]
    results = [AdResult(ads[0], success=True, error=None)]
    client.post_off_complete(ads, results)
    assert web_client.chat_postMessage.call_count == 2


def test_post_daily_preview_sends_main_then_thread(mock_slack):
    client, web_client = mock_slack
    off_today = [make_ad_row("META", "배너_A")]
    on_tomorrow = [make_ad_row("TIKTOK", "영상_C")]
    client.post_daily_preview(off_today, on_tomorrow)
    assert web_client.chat_postMessage.call_count == 2


def test_post_on_complete_thread_has_result_summary(mock_slack):
    client, web_client = mock_slack
    ads = [make_ad_row("META", "배너_A")]
    results = [AdResult(ads[0], success=True, error=None)]
    client.post_on_complete(ads, results)
    # 두 번째 호출(스레드)의 text에 소재명 포함 확인
    thread_call = web_client.chat_postMessage.call_args_list[1]
    assert "배너_A" in thread_call.kwargs.get("text", "") or "배너_A" in str(thread_call)


def test_post_on_complete_thread_uses_main_ts(mock_slack):
    client, web_client = mock_slack
    ads = [make_ad_row()]
    results = [AdResult(ads[0], success=True, error=None)]
    client.post_on_complete(ads, results)
    thread_call = web_client.chat_postMessage.call_args_list[1]
    assert thread_call.kwargs.get("thread_ts") == "1234567890.123456"


def test_ad_result_defaults_error_to_none():
    ad = make_ad_row()
    result = AdResult(ad_row=ad, success=True)
    assert result.error is None


def test_post_error_sends_one_message(mock_slack):
    client, web_client = mock_slack
    client.post_error("테스트 오류 메시지")
    assert web_client.chat_postMessage.call_count == 1


def test_post_daily_preview_empty_lists_sends_no_schedule_message(mock_slack):
    client, web_client = mock_slack
    client.post_daily_preview([], [])
    # 메인 메시지 1회, 스레드 댓글 1회
    assert web_client.chat_postMessage.call_count == 2
    thread_call = web_client.chat_postMessage.call_args_list[1]
    text = thread_call.kwargs.get("text", "") or str(thread_call)
    assert "오늘 예정된 광고 일정이 없습니다." in text
