# Ad Automation

Google Sheets 일정 기반으로 Meta, Google, TikTok, Criteo 광고를 자동 On/Off하고 Slack으로 알림을 전송한다.

## 실행 스케줄

| 시각 (KST) | 동작 |
|------------|------|
| 00:00 | 라이브 일자 = 오늘인 소재 → On + Slack 완료 알림 |
| 09:00 | 오늘 Off 예정 + 내일 On 예정 소재 Slack 예고 알림 |
| 23:30 | 종료일 = 오늘인 소재 → Off + Slack 완료 알림 |

## 로컬 실행

```bash
cp .env.example .env
# .env에 실제 값 입력

pip install -r requirements.txt
python -m src.main preview   # on / off / preview
```

## GitHub Secrets 등록

레포 **Settings → Secrets and variables → Actions** 에서 `.env.example`의 모든 키를 등록한다.

## 스프레드시트 구조

기존 URL 빌더 시트를 그대로 사용한다.

| 역할 | 컬럼명 | 섹션 | 형식 |
|------|--------|------|------|
| On 기준일 | 라이브 일자 | 광고 | YYMMDD |
| Off 기준일 | 종료일 | 프로모션 정보 | YYMMDD |
| 매체 | 매체 | 매체 세팅 네이밍 | META / GOOGLE / TIKTOK / CRITEO |
| 캠페인 | 캠페인 | 매체 세팅 네이밍 | 텍스트 |
| 광고그룹 | 광고그룹 | 매체 세팅 네이밍 | 텍스트 |
| 소재 | 소재 | 매체 세팅 네이밍 | 텍스트 |

시트에 `자동화 상태` / `마지막 처리 시각` 컬럼을 추가하면 처리 결과가 자동 기록된다.

## 새 매체 추가 (예: Snapchat)

1. `src/platforms/snapchat.py` 생성 — `AdPlatform` 상속, `turn_on` / `turn_off` 구현
2. `src/main.py`의 `PLATFORM_MAP`에 `"SNAPCHAT": SnapchatPlatform` 추가
3. `.env.example`과 GitHub Secrets에 해당 API 키 추가

## 팀 Org 이전

레포 **Settings → General → Transfer repository** → 팀 Organization 선택.  
이전 후 새 레포에서 Secrets 재등록 필요.

## 실행 로그 조회 (Supabase)

```sql
-- 이번 달 매체별 실패 건수
SELECT platform, COUNT(*) FROM ad_logs
WHERE success = false AND executed_at >= '2026-06-01'
GROUP BY platform;

-- 특정 소재 전체 이력
SELECT * FROM ad_logs WHERE creative = '배너_A안'
ORDER BY executed_at DESC;
```
