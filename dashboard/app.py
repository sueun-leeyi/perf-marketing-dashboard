import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from glob import glob
import datetime

st.set_page_config(
    page_title="광고 성과 대시보드",
    page_icon=":material/bar_chart:",
    layout="wide",
)

# ── 글로벌 CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --indigo:  #6366F1;
  --violet:  #8B5CF6;
  --pink:    #EC4899;
  --mint:    #10B981;
  --bg:      #F5F7FF;
  --card:    #FFFFFF;
  --card2:   #F0F2FF;
  --border:  rgba(99,102,241,0.12);
  --text:    #1E1E3A;
  --muted:   #7C7CA8;
}

/* 전체 폰트 */
html, body, [class*="css"], .stMarkdown, .stMetric, button, input {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
}

/* 배경 */
.stApp {
  background-color: var(--bg) !important;
  background-image:
    radial-gradient(circle, rgba(99,102,241,0.05) 1px, transparent 1px),
    radial-gradient(circle at 85% 15%, rgba(139,92,246,0.07) 0%, transparent 45%),
    radial-gradient(circle at 15% 85%, rgba(236,72,153,0.05) 0%, transparent 45%);
  background-size: 28px 28px, 100% 100%, 100% 100%;
}

/* 사이드바 */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #FFFFFF 0%, #F0F2FF 100%) !important;
  border-right: 1px solid var(--border) !important;
}

/* 탭 */
.stTabs [data-baseweb="tab-list"] {
  background: var(--card) !important;
  border-radius: 999px !important;
  padding: 4px !important;
  gap: 2px !important;
  border: 1px solid var(--border) !important;
  width: fit-content !important;
  box-shadow: 0 2px 12px rgba(99,102,241,0.08) !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 999px !important;
  padding: 6px 20px !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  color: var(--muted) !important;
  background: transparent !important;
  transition: all 0.3s cubic-bezier(0.32,0.72,0,1) !important;
}
.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, var(--indigo), var(--violet)) !important;
  color: #FFFFFF !important;
  box-shadow: 0 4px 14px rgba(99,102,241,0.35) !important;
}
.stTabs [data-baseweb="tab-border"]    { display: none !important; }
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }

/* 메트릭 카드 */
[data-testid="stMetric"] {
  background: var(--card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 18px !important;
  padding: 18px 20px !important;
  box-shadow: 0 2px 16px rgba(99,102,241,0.07) !important;
  transition: transform 0.3s cubic-bezier(0.32,0.72,0,1),
              box-shadow 0.3s cubic-bezier(0.32,0.72,0,1) !important;
}
[data-testid="stMetric"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 28px rgba(99,102,241,0.14) !important;
}
[data-testid="stMetricLabel"] {
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.1em !important;
  text-transform: uppercase !important;
  color: var(--muted) !important;
}
[data-testid="stMetricValue"] {
  font-size: 22px !important;
  font-weight: 800 !important;
  color: var(--text) !important;
  letter-spacing: -0.02em !important;
}
[data-testid="stMetricDelta"] svg { display: none !important; }
[data-testid="stMetricDelta"] > div {
  font-size: 12px !important;
  font-weight: 600 !important;
  padding: 2px 8px !important;
  border-radius: 999px !important;
  width: fit-content !important;
}

/* 컨테이너 카드 */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 20px !important;
  box-shadow: 0 2px 16px rgba(99,102,241,0.06) !important;
  overflow: hidden !important;
}

/* 데이터프레임 */
[data-testid="stDataFrame"] {
  border-radius: 14px !important;
  overflow: hidden !important;
}
[data-testid="stDataFrame"] table { font-size: 13px !important; }
[data-testid="stDataFrame"] thead th {
  background: var(--card2) !important;
  color: var(--indigo) !important;
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.08em !important;
  text-transform: uppercase !important;
  border-bottom: 1px solid var(--border) !important;
}

/* segmented control */
[data-testid="stSegmentedControl"] {
  background: var(--card) !important;
  border-radius: 999px !important;
  border: 1px solid var(--border) !important;
  padding: 3px !important;
}
[data-testid="stSegmentedControl"] label {
  border-radius: 999px !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  transition: all 0.25s cubic-bezier(0.32,0.72,0,1) !important;
}

/* selectbox / multiselect */
[data-baseweb="select"] > div,
[data-baseweb="input"] {
  background: var(--card2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}

/* 버튼 */
.stButton > button {
  background: linear-gradient(135deg, var(--indigo), var(--violet)) !important;
  color: #FFFFFF !important;
  border: none !important;
  border-radius: 999px !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  padding: 10px 24px !important;
  box-shadow: 0 4px 14px rgba(99,102,241,0.3) !important;
  transition: all 0.3s cubic-bezier(0.32,0.72,0,1) !important;
}
.stButton > button:hover {
  transform: translateY(-1px) scale(1.02) !important;
  box-shadow: 0 8px 24px rgba(99,102,241,0.4) !important;
}

/* download button */
[data-testid="stDownloadButton"] > button {
  background: var(--card2) !important;
  color: var(--indigo) !important;
  border: 1px solid var(--border) !important;
  border-radius: 999px !important;
  font-weight: 700 !important;
}

/* divider */
hr { border-color: var(--border) !important; }

/* 경고/info 박스 */
[data-testid="stAlert"] {
  border-radius: 14px !important;
  border: 1px solid rgba(99,102,241,0.15) !important;
  background: rgba(99,102,241,0.04) !important;
}

/* 제목 */
h1 {
  font-weight: 800 !important;
  letter-spacing: -0.03em !important;
  background: linear-gradient(135deg, var(--indigo) 0%, var(--pink) 100%);
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
}
h2, h3 {
  font-weight: 700 !important;
  letter-spacing: -0.02em !important;
  color: var(--text) !important;
}

/* caption */
[data-testid="stCaptionContainer"] {
  color: var(--muted) !important;
  font-size: 12px !important;
}
</style>
""", unsafe_allow_html=True)

DATA_DIR = Path(__file__).parent.parent  # 리포 루트 = data/ 가 있는 곳

CHANNEL_SOURCE_MAP = {
    "구글": "googleadwords_int",
    "메타": "Facebook Ads",
    "네이버": "naver_search",
}

METRIC_COLS = [
    "노출", "클릭", "CPC", "CTR",
    "비용",
    "구매", "구매CVR", "구매CPA", "매출", "ROAS", "객단가",
    "회원가입", "회원가입CVR", "회원가입CPA",
]

METRIC_FMT = {
    "노출": "{:,.0f}", "클릭": "{:,.0f}", "CPC": "₩{:,.0f}", "CTR": "{:.2f}%",
    "비용": "₩{:,.0f}", "구매": "{:,.0f}", "구매CVR": "{:.2f}%", "구매CPA": "₩{:,.0f}",
    "매출": "₩{:,.0f}", "ROAS": "{:.1f}%", "객단가": "₩{:,.0f}",
    "회원가입": "{:,.0f}", "회원가입CVR": "{:.2f}%", "회원가입CPA": "₩{:,.0f}",
}

# ROAS·매출·구매·회원가입은 증가=good, 비용·CPA는 감소=good
METRIC_HIGHER_IS_BETTER = {
    "비용": False, "CPC": False, "구매CPA": False, "회원가입CPA": False,
}

PLOTLY_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Plus Jakarta Sans", color="#1E1E3A", size=12),
    margin=dict(t=10, b=10, l=0, r=0),
    xaxis=dict(gridcolor="rgba(99,102,241,0.08)", zerolinecolor="rgba(99,102,241,0.12)"),
    yaxis=dict(gridcolor="rgba(99,102,241,0.08)", zerolinecolor="rgba(99,102,241,0.12)"),
    coloraxis_colorbar=dict(tickfont=dict(color="#1E1E3A")),
    showlegend=True,
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#1E1E3A")),
)

BENCHMARKS = {
    "ROAS":   {"threshold": 500,   "op": "gte", "label": "ROAS ≥ 500%",        "fmt": "{:.1f}%"},
    "구매CPA": {"threshold": 15000, "op": "lte", "label": "구매CPA ≤ ₩15,000",  "fmt": "₩{:,.0f}"},
    "클릭갭":  {"threshold": 30,    "op": "lte", "label": "클릭갭 ≤ 30%",       "fmt": "{:.1f}%"},
}


# ── 데이터 로드 ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_data():
    ch_files = sorted(glob(str(DATA_DIR / "data" / "channel" / "*" / "*.parquet")))
    af_files = sorted(glob(str(DATA_DIR / "data" / "appsflyer" / "*" / "*.parquet")))
    if not ch_files:
        return pd.DataFrame()

    ch = pd.concat([pd.read_parquet(f) for f in ch_files], ignore_index=True)
    af = pd.concat([pd.read_parquet(f) for f in af_files], ignore_index=True)

    ch["일"] = pd.to_datetime(ch["일"])
    af["채널"] = af["미디어소스"].map({v: k for k, v in CHANNEL_SOURCE_MAP.items()})
    af["일"] = pd.to_datetime(af["일"])

    merge_keys = ["일", "채널", "캠페인", "그룹", "소재"]
    af_renamed = af[merge_keys + ["클릭", "회원가입", "구매", "구매매출"]].rename(columns={
        "클릭": "AF_클릭", "회원가입": "AF_회원가입",
        "구매": "AF_구매", "구매매출": "AF_구매매출",
    })
    return ch.merge(af_renamed, on=merge_keys, how="left")


def calc_metrics(g: pd.DataFrame) -> pd.DataFrame:
    g = g.copy()
    g["CPC"]        = (g["비용"] / g["클릭"]).round(0)
    g["CTR"]        = (g["클릭"] / g["노출"] * 100).round(2)
    g["구매CVR"]    = (g["구매"] / g["클릭"] * 100).round(2)
    g["구매CPA"]    = (g["비용"] / g["구매"]).round(0)
    g["ROAS"]       = (g["매출"] / g["비용"] * 100).round(1)
    g["객단가"]     = (g["매출"] / g["구매"]).round(0)
    g["회원가입CVR"] = (g["회원가입"] / g["클릭"] * 100).round(2)
    g["회원가입CPA"] = (g["비용"] / g["회원가입"]).round(0)
    return g


def agg_by(df: pd.DataFrame, by) -> pd.DataFrame:
    cols = by if isinstance(by, list) else [by]
    g = (
        df.groupby(cols)
        .agg(노출=("노출","sum"), 클릭=("클릭","sum"), 비용=("비용","sum"),
             구매=("AF_구매","sum"), 매출=("AF_구매매출","sum"), 회원가입=("AF_회원가입","sum"))
        .reset_index()
    )
    return calc_metrics(g)


def render_table(summary: pd.DataFrame, dim_col: str):
    summary = summary.sort_values("ROAS", ascending=False)
    cols = [dim_col] + [c for c in METRIC_COLS if c in summary.columns]
    fmt = {k: v for k, v in METRIC_FMT.items() if k in summary.columns}
    st.dataframe(summary[cols].style.format(fmt), hide_index=True)


def delta_color(metric: str, val: float) -> str:
    higher_is_better = METRIC_HIGHER_IS_BETTER.get(metric, True)
    if val > 0:
        return "normal" if higher_is_better else "inverse"
    elif val < 0:
        return "inverse" if higher_is_better else "normal"
    return "off"


# ── 로드 ──────────────────────────────────────────────────────────────────────
df = load_data()
if df.empty:
    st.error("데이터 파일을 찾을 수 없습니다.")
    st.stop()

all_dates   = sorted(df["일"].dt.date.unique())
latest_date = all_dates[-1]
prev_date   = all_dates[-2] if len(all_dates) >= 2 else None

# ── 사이드바 필터 (탭 ②③④⑤용) ───────────────────────────────────────────────
with st.sidebar:
    st.header("필터")
    st.caption("탭 ①(오늘의 요약)에는 적용되지 않습니다.")
    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        start_date = st.date_input("시작일", value=all_dates[0],
                                   min_value=all_dates[0], max_value=all_dates[-1])
    with col_b:
        end_date = st.date_input("종료일", value=all_dates[-1],
                                 min_value=all_dates[0], max_value=all_dates[-1])
    if start_date > end_date:
        start_date, end_date = end_date, start_date

    channels = st.multiselect("채널", df["채널"].unique().tolist(),
                               default=df["채널"].unique().tolist())
    purposes = st.multiselect("캠페인 목적", df["캠페인목적"].unique().tolist(),
                               default=df["캠페인목적"].unique().tolist())

fdf = df[
    (df["일"].dt.date >= start_date) & (df["일"].dt.date <= end_date) &
    df["채널"].isin(channels) & df["캠페인목적"].isin(purposes)
]


# ── 탭 ────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "① 오늘의 요약", "② 성과 분석", "③ 기간 비교", "④ 클릭 품질", "⑤ 원본 데이터"
])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 탭 ① 오늘의 요약
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab1:
    today_df = df[df["일"].dt.date == latest_date]
    prev_df  = df[df["일"].dt.date == prev_date] if prev_date else pd.DataFrame()

    def kpi(df_):
        비용     = df_["비용"].sum()
        매출     = df_["AF_구매매출"].sum()
        구매     = df_["AF_구매"].sum()
        회원가입  = df_["AF_회원가입"].sum()
        클릭     = df_["클릭"].sum()
        af_클릭  = df_["AF_클릭"].sum()
        return {
            "비용":    비용,
            "매출":    매출,
            "구매":    구매,
            "회원가입": 회원가입,
            "클릭":    클릭,
            "AF_클릭": af_클릭,
            "ROAS":    매출 / 비용 * 100 if 비용 else 0,
            "구매CPA": 비용 / 구매 if 구매 else 0,
        }

    t = kpi(today_df)
    p = kpi(prev_df) if not prev_df.empty else None

    st.title(f":material/bar_chart: 오늘의 요약")
    st.caption(f"기준일: **{latest_date}** (전일 대비 비교: {prev_date if prev_date else '데이터 없음'})")
    st.divider()

    # KPI 카드
    def fmt_delta(key, cur, prv):
        if prv is None or prv == 0:
            return None, "off"
        d = cur - prv
        pct = d / abs(prv) * 100
        sign = "+" if d > 0 else ""
        label = f"{sign}{pct:.1f}%"
        return label, delta_color(key, d)

    kpi_items = [
        ("비용",    f"₩{t['비용']:,.0f}"),
        ("매출",    f"₩{t['매출']:,.0f}"),
        ("ROAS",    f"{t['ROAS']:.1f}%"),
        ("구매",    f"{t['구매']:,.0f}"),
        ("구매CPA", f"₩{t['구매CPA']:,.0f}"),
        ("회원가입", f"{t['회원가입']:,.0f}"),
    ]

    with st.container(horizontal=True):
        for key, val in kpi_items:
            d_label, d_color = fmt_delta(key, t[key], p[key] if p is not None else None)
            st.metric(key, val, delta=d_label, delta_color=d_color, border=True)

    st.space("medium")

    # 벤치마크 달성 현황
    today_agg = agg_by(today_df, "채널")
    overall_roas   = (today_df["AF_구매매출"].sum() / today_df["비용"].sum() * 100) if today_df["비용"].sum() else 0
    overall_cpa    = (today_df["비용"].sum() / today_df["AF_구매"].sum()) if today_df["AF_구매"].sum() else 0
    ch_clicks      = today_df["클릭"].sum()
    af_clicks      = today_df["AF_클릭"].sum()
    click_gap      = (ch_clicks - af_clicks) / ch_clicks * 100 if ch_clicks else 0

    bm_vals = {"ROAS": overall_roas, "구매CPA": overall_cpa, "클릭갭": click_gap}

    with st.container(border=True):
        st.subheader(":material/checklist: 벤치마크 달성 현황")
        for key, cfg in BENCHMARKS.items():
            val = bm_vals[key]
            if cfg["op"] == "gte":
                ok = val >= cfg["threshold"]
            else:
                ok = val <= cfg["threshold"]
            icon  = "✅" if ok else "⚠️"
            color = "green" if ok else "orange"
            label = cfg["label"]
            shown = cfg["fmt"].format(val)
            st.markdown(f"{icon} &nbsp; **{label}** &nbsp;→&nbsp; :{color}[{shown}]")

    st.space("medium")

    col1, col2 = st.columns(2)

    # 채널별 ROAS 바 차트
    with col1:
        with st.container(border=True, height="stretch"):
            st.subheader("채널별 ROAS")
            fig = px.bar(
                today_agg.sort_values("ROAS", ascending=True),
                x="ROAS", y="채널", orientation="h",
                color="ROAS", color_continuous_scale="RdYlGn",
                text="ROAS", labels={"ROAS": "ROAS (%)"},
            )
            fig.update_layout(**{**PLOTLY_BASE, "showlegend": False})
            st.plotly_chart(fig)

    # 소재 TOP3 / 하위3
    with col2:
        with st.container(border=True, height="stretch"):
            st.subheader("소재 TOP 3 / 하위 3 (ROAS 기준)")
            cr_sum = agg_by(today_df, "소재").sort_values("ROAS", ascending=False)
            top3  = cr_sum.head(3)
            bot3  = cr_sum.tail(3).sort_values("ROAS")

            show_cols = ["소재", "비용", "ROAS", "구매CPA"]
            show_fmt  = {"비용": "₩{:,.0f}", "ROAS": "{:.1f}%", "구매CPA": "₩{:,.0f}"}

            st.markdown("**🏆 상위 3**")
            st.dataframe(top3[show_cols].style.format(show_fmt), hide_index=True)
            st.markdown("**📉 하위 3**")
            st.dataframe(bot3[show_cols].style.format(show_fmt), hide_index=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 탭 ② 성과 분석
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab2:
    dim_map = {
        "채널": "채널", "캠페인 목적": "캠페인목적",
        "캠페인": "캠페인", "그룹": "그룹", "소재": "소재",
    }
    dim_label = st.segmented_control("분석 기준", list(dim_map.keys()), default="채널")
    dim_col   = dim_map[dim_label]

    grp = agg_by(fdf, dim_col)

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader(f"{dim_label}별 비용")
            fig = px.bar(
                grp.sort_values("비용", ascending=True),
                x="비용", y=dim_col, orientation="h",
                color=dim_col, text_auto=".2s",
            )
            fig.update_layout(**{**PLOTLY_BASE, "showlegend": False})
            st.plotly_chart(fig)
    with col2:
        with st.container(border=True):
            st.subheader(f"{dim_label}별 ROAS")
            fig = px.bar(
                grp.sort_values("ROAS", ascending=True),
                x="ROAS", y=dim_col, orientation="h",
                color="ROAS", color_continuous_scale="RdYlGn", text="ROAS",
            )
            fig.update_layout(**{**PLOTLY_BASE, "showlegend": False})
            st.plotly_chart(fig)

    with st.container(border=True):
        st.subheader(f"{dim_label}별 전체 지표 (ROAS 순)")
        render_table(grp, dim_col)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 탭 ③ 기간 비교
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab3:
    today = latest_date
    this_monday = today - datetime.timedelta(days=today.weekday())
    last_monday = this_monday - datetime.timedelta(weeks=1)
    this_month_start = today.replace(day=1)
    last_month_end   = this_month_start - datetime.timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    preset = st.segmented_control(
        "비교 기간",
        ["어제 vs 그저께", "이번 주 vs 지난 주", "이번 달 vs 지난 달", "직접 입력"],
        default="어제 vs 그저께",
    )

    if preset == "어제 vs 그저께":
        a_start = a_end = today
        b_start = b_end = prev_date if prev_date else today
    elif preset == "이번 주 vs 지난 주":
        a_start, a_end = this_monday, today
        b_start, b_end = last_monday, last_monday + datetime.timedelta(days=6)
    elif preset == "이번 달 vs 지난 달":
        a_start, a_end = this_month_start, today
        b_start, b_end = last_month_start, last_month_end
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**기간 A**")
            ca1, ca2 = st.columns(2)
            a_start = ca1.date_input("A 시작", value=today, key="a_s")
            a_end   = ca2.date_input("A 종료", value=today, key="a_e")
        with c2:
            st.markdown("**기간 B**")
            cb1, cb2 = st.columns(2)
            b_start = cb1.date_input("B 시작", value=prev_date or today, key="b_s")
            b_end   = cb2.date_input("B 종료", value=prev_date or today, key="b_e")

    comp_dim_label = st.segmented_control(
        "분석 단위", ["채널", "캠페인 목적"], default="채널", key="comp_dim"
    )
    comp_dim = "채널" if comp_dim_label == "채널" else "캠페인목적"

    df_a = df[(df["일"].dt.date >= a_start) & (df["일"].dt.date <= a_end) & df["채널"].isin(channels)]
    df_b = df[(df["일"].dt.date >= b_start) & (df["일"].dt.date <= b_end) & df["채널"].isin(channels)]

    def agg_total(d):
        return {
            "비용":    d["비용"].sum(),
            "노출":    d["노출"].sum(),
            "클릭":    d["클릭"].sum(),
            "구매":    d["AF_구매"].sum(),
            "매출":    d["AF_구매매출"].sum(),
            "회원가입": d["AF_회원가입"].sum(),
        }

    def enrich(s):
        s = dict(s)
        s["ROAS"]       = s["매출"] / s["비용"] * 100 if s["비용"] else 0
        s["CPC"]        = s["비용"] / s["클릭"] if s["클릭"] else 0
        s["CTR"]        = s["클릭"] / s["노출"] * 100 if s["노출"] else 0
        s["구매CPA"]    = s["비용"] / s["구매"] if s["구매"] else 0
        s["객단가"]     = s["매출"] / s["구매"] if s["구매"] else 0
        s["회원가입CPA"] = s["비용"] / s["회원가입"] if s["회원가입"] else 0
        return s

    ta = enrich(agg_total(df_a))
    tb = enrich(agg_total(df_b))

    # 전체 요약 카드
    st.subheader(f"전체 비교  ({a_start}~{a_end}  vs  {b_start}~{b_end})")
    summary_metrics = ["비용", "매출", "ROAS", "구매", "구매CPA", "회원가입"]
    fmt_map = {"비용": "₩{:,.0f}", "매출": "₩{:,.0f}", "ROAS": "{:.1f}%",
               "구매": "{:,.0f}", "구매CPA": "₩{:,.0f}", "회원가입": "{:,.0f}"}

    with st.container(horizontal=True):
        for m in summary_metrics:
            cur, prev_v = ta[m], tb[m]
            d = cur - prev_v
            pct = d / abs(prev_v) * 100 if prev_v else 0
            sign = "+" if d > 0 else ""
            d_label = f"{sign}{pct:.1f}%"
            d_color = delta_color(m, d)
            raw_fmt = fmt_map[m]
            st.metric(m, raw_fmt.format(cur), delta=d_label,
                      delta_color=d_color, border=True)

    st.divider()

    # 단위별 증감 테이블
    ga = agg_by(df_a, comp_dim).set_index(comp_dim)
    gb = agg_by(df_b, comp_dim).set_index(comp_dim)

    comp_metrics = ["비용", "매출", "ROAS", "구매", "구매CPA", "구매CVR", "회원가입", "회원가입CPA", "CTR", "CPC"]
    rows = []
    for idx in ga.index:
        for m in comp_metrics:
            if m not in ga.columns:
                continue
            va = ga.loc[idx, m] if idx in ga.index else 0
            vb = gb.loc[idx, m] if idx in gb.index else 0
            d  = va - vb
            pct = d / abs(vb) * 100 if vb else 0
            rows.append({comp_dim: idx, "지표": m,
                         f"A ({a_start}~{a_end})": va,
                         f"B ({b_start}~{b_end})": vb,
                         "증감": d, "증감률(%)": round(pct, 1)})

    comp_df = pd.DataFrame(rows)

    with st.container(border=True):
        st.subheader(f"{comp_dim_label}별 기간 비교 상세")
        dim_filter = st.selectbox(comp_dim, ["전체"] + list(ga.index))
        view = comp_df if dim_filter == "전체" else comp_df[comp_df[comp_dim] == dim_filter]
        st.dataframe(
            view.style.format({
                f"A ({a_start}~{a_end})": "{:,.1f}",
                f"B ({b_start}~{b_end})": "{:,.1f}",
                "증감": "{:,.1f}", "증감률(%)": "{:+.1f}%",
            }),
            hide_index=True,
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 탭 ④ 클릭 품질
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab4:
    st.subheader("매체 클릭 vs AF 클릭 비교")
    st.caption("채널 리포트 클릭 ↔ 앱스플라이어 어트리뷰션 클릭 간 차이를 확인합니다.")

    click_dim_label = st.segmented_control(
        "비교 기준", ["채널", "캠페인", "그룹", "소재"], default="채널", key="click_dim"
    )

    cg = (
        fdf.groupby(click_dim_label)
        .agg(매체_클릭=("클릭","sum"), AF_클릭=("AF_클릭","sum"), 비용=("비용","sum"))
        .reset_index()
    )
    cg["클릭_차이"] = cg["매체_클릭"] - cg["AF_클릭"]
    cg["클릭_차이율(%)"] = (cg["클릭_차이"] / cg["매체_클릭"] * 100).round(1)

    WARN_THRESHOLD = 30
    warn_rows = cg[cg["클릭_차이율(%)"] > WARN_THRESHOLD]
    if not warn_rows.empty:
        names = ", ".join(warn_rows[click_dim_label].astype(str).tolist())
        st.warning(f"⚠️ 클릭갭 30% 초과: **{names}** — 어트리뷰션 이슈 검토 필요")

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("매체 클릭 vs AF 클릭")
            melted = cg.melt(id_vars=click_dim_label, value_vars=["매체_클릭","AF_클릭"],
                             var_name="구분", value_name="클릭수")
            fig = px.bar(melted, x=click_dim_label, y="클릭수", color="구분",
                         barmode="group", text_auto=".2s",
                         color_discrete_map={"매체_클릭":"#6366F1","AF_클릭":"#EC4899"})
            fig.update_layout(**{**PLOTLY_BASE, "xaxis_tickangle": -20})
            st.plotly_chart(fig)
    with col2:
        with st.container(border=True):
            st.subheader("클릭 차이율 (%)")
            fig = px.bar(
                cg.sort_values("클릭_차이율(%)", ascending=True),
                x="클릭_차이율(%)", y=click_dim_label, orientation="h",
                color="클릭_차이율(%)", color_continuous_scale="RdYlGn_r",
                text="클릭_차이율(%)",
            )
            fig.add_vline(x=30, line_dash="dash", line_color="#EC4899",
                          annotation_text="기준 30%", annotation_position="top right",
                          annotation_font_color="#EC4899")
            fig.update_layout(**PLOTLY_BASE)
            st.plotly_chart(fig)

    with st.container(border=True):
        st.dataframe(
            cg.style.format({"매체_클릭":"{:,.0f}","AF_클릭":"{:,.0f}",
                             "클릭_차이":"{:,.0f}","클릭_차이율(%)":"{:.1f}%","비용":"₩{:,.0f}"}),
            hide_index=True,
        )

    st.info("**클릭 차이 원인**: 앱 미설치 유저, 봇 트래픽 필터링, 어트리뷰션 윈도우 차이, "
            "뷰스루 어트리뷰션 미포함. 네이버(자체채널)는 구조적으로 더 크게 발생.")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 탭 ⑤ 원본 데이터
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab5:
    with st.container(border=True):
        st.subheader("조인된 원본 데이터")
        st.caption(f"총 {len(fdf):,}행 ({start_date} ~ {end_date})")
        st.dataframe(fdf, hide_index=True)

    st.download_button(
        ":material/download: CSV 다운로드",
        fdf.to_csv(index=False).encode("utf-8-sig"),
        file_name="joined_data.csv",
        mime="text/csv",
    )
