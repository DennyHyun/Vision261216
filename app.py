import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# 1. 페이지 기본 설정 (가장 먼저 호출되어야 함)
st.set_page_config(
    page_title="제조 품질 현황 대시보드",
    page_icon="🏭",
    layout="wide",
)


# 2. 기본 샘플 데이터 생성 함수 (CSV 미업로드 시 사용)
@st.cache_data
def generate_sample_data() -> pd.DataFrame:
    np.random.seed(42)
    dates = pd.date_range(start="2026-10-01", end="2026-10-10", freq="D").strftime("%Y-%m-%d").tolist()
    products = ["P001", "P002", "P003", "P004"]
    defects = ["Scratch", "Crack", "Dent", "Contamination"]

    rows = []
    # 요구사항 예시 데이터 4건 포함
    rows.extend([
        {"inspection_date": "2026-10-01", "product_id": "P001", "result": "OK", "defect_type": "None", "confidence": 0.98},
        {"inspection_date": "2026-10-01", "product_id": "P002", "result": "NG", "defect_type": "Scratch", "confidence": 0.91},
        {"inspection_date": "2026-10-02", "product_id": "P003", "result": "OK", "defect_type": "None", "confidence": 0.96},
        {"inspection_date": "2026-10-02", "product_id": "P004", "result": "NG", "defect_type": "Crack", "confidence": 0.88},
    ])

    # 추가 테스트 데이터 46건 생성 (총 50건)
    for _ in range(46):
        date_str = str(np.random.choice(dates))
        prod = str(np.random.choice(products))
        res = str(np.random.choice(["OK", "NG"], p=[0.8, 0.2]))
        defect = "None" if res == "OK" else str(np.random.choice(defects))
        conf = round(float(np.random.uniform(0.85, 0.99)), 2)
        rows.append({
            "inspection_date": date_str,
            "product_id": prod,
            "result": res,
            "defect_type": defect,
            "confidence": conf,
        })

    df = pd.DataFrame(rows)
    df["inspection_date"] = pd.to_datetime(df["inspection_date"]).dt.date
    return df


# 3. 데이터 전처리 및 검증 함수
def load_and_clean_data(uploaded_file) -> pd.DataFrame:
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            required_cols = {"inspection_date", "product_id", "result", "defect_type", "confidence"}
            if not required_cols.issubset(df.columns):
                st.sidebar.error(f"필수 컬럼이 누락되었습니다: {required_cols - set(df.columns)}")
                return generate_sample_data()

            df["inspection_date"] = pd.to_datetime(df["inspection_date"]).dt.date
            df["result"] = df["result"].astype(str).str.upper().str.strip()
            # pandas가 문자열 'None'이나 빈 값을 NaN으로 읽는 문제 방지
            df["defect_type"] = df["defect_type"].fillna("None").astype(str).str.strip()
            df.loc[df["defect_type"].isin(["", "nan", "NaN"]), "defect_type"] = "None"
            return df
        except Exception as e:
            st.sidebar.error(f"CSV 파일을 읽는 중 오류가 발생했습니다: {e}")
            return generate_sample_data()
    return generate_sample_data()


# --- 메인 화면 헤더 ---
st.title("제조 품질 현황 대시보드")
st.caption("AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링")

# --- 사이드바: 데이터 업로드 및 필터 ---
st.sidebar.header("⚙️ 데이터 및 필터 설정")

uploaded_file = st.sidebar.file_uploader("검사 결과 CSV 업로드", type=["csv"])
df_raw = load_and_clean_data(uploaded_file)

if uploaded_file is None:
    st.sidebar.info("현재 내장된 샘플 데이터(50건)를 표시 중입니다.")
else:
    st.sidebar.success(f"업로드 완료 ({len(df_raw)}건)")

# 날짜 필터
min_date = df_raw["inspection_date"].min()
max_date = df_raw["inspection_date"].max()
date_range = st.sidebar.date_input(
    "📅 검사 날짜 범위",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# 제품 필터
all_products = sorted(df_raw["product_id"].unique().tolist())
selected_products = st.sidebar.multiselect(
    "📦 제품 ID 선택",
    options=all_products,
    default=all_products,
)

# 검사 결과 필터
selected_result = st.sidebar.radio(
    "🔍 검사 결과 (OK / NG)",
    options=["전체", "OK", "NG"],
    index=0,
)

# --- 필터 적용 ---
df_filtered = df_raw.copy()

# 날짜 범위가 시작일과 종료일 모두 선택된 경우에만 필터 적용
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    df_filtered = df_filtered[
        (df_filtered["inspection_date"] >= start_date)
        & (df_filtered["inspection_date"] <= end_date)
    ]

if selected_products:
    df_filtered = df_filtered[df_filtered["product_id"].isin(selected_products)]
else:
    df_filtered = df_filtered.iloc[0:0]  # 선택된 제품이 없으면 빈 데이터프레임

if selected_result != "전체":
    df_filtered = df_filtered[df_filtered["result"] == selected_result]

# 업로드 데이터 미리보기 (접이식)
with st.expander("📂 원본 데이터 미리보기 및 샘플 CSV 다운로드", expanded=False):
    st.dataframe(df_raw.head(10), use_container_width=True)
    csv_sample = df_raw.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="테스트용 CSV 파일 다운로드",
        data=csv_sample,
        file_name="sample_inspection_data.csv",
        mime="text/csv",
    )

st.divider()

# 필터 결과 데이터가 0건일 때 예외 처리
if df_filtered.empty:
    st.warning("선택한 필터 조건에 해당하는 검사 데이터가 없습니다. 사이드바 필터를 조정해 주세요.")
    st.stop()

# --- 상단: 핵심 KPI 카드 ---
total_count = len(df_filtered)
ok_count = int((df_filtered["result"] == "OK").sum())
ng_count = int((df_filtered["result"] == "NG").sum())
defect_rate = (ng_count / total_count * 100) if total_count > 0 else 0.0

col1, col2, col3, col4 = st.columns(4)
col1.metric("전체 검사 건수", f"{total_count:,} 건")
col2.metric("정상 수량 (OK)", f"{ok_count:,} 건")
col3.metric("불량 수량 (NG)", f"{ng_count:,} 건")
col4.metric("불량률", f"{defect_rate:.1f} %")

st.divider()

# --- 중단: 그래프 영역 (3열 구성: 선그래프 + 파이차트 + 막대그래프) ---
chart_col1, chart_col2, chart_col3 = st.columns([1.2, 1, 1])

with chart_col1:
    st.subheader("📈 날짜별 검사 및 불량 추이")
    daily_summary = (
        df_filtered.groupby(["inspection_date", "result"])
        .size()
        .unstack(fill_value=0)
    )
    for status in ["OK", "NG"]:
        if status not in daily_summary.columns:
            daily_summary[status] = 0
    daily_summary = daily_summary[["OK", "NG"]]
    st.line_chart(daily_summary, color=["#2E86C1", "#E74C3C"])

with chart_col2:
    st.subheader("🥧 정상 / 불량 비율 (Pie)")
    result_counts = (
        df_filtered["result"]
        .value_counts()
        .rename_axis("판정")
        .reset_index(name="건수")
    )
    fig_pie = px.pie(
        result_counts,
        names="판정",
        values="건수",
        color="판정",
        color_discrete_map={"OK": "#2E86C1", "NG": "#E74C3C"},
        hole=0.35,  # 도넛 형태 파이 차트
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    fig_pie.update_layout(
        margin=dict(t=10, b=10, l=10, r=10),
        height=320,
        showlegend=True,
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with chart_col3:
    st.subheader("📊 불량 유형별 발생 건수")
    ng_only = df_filtered[df_filtered["result"] == "NG"]
    if ng_only.empty:
        st.info("선택된 조건에서 발생한 불량(NG) 데이터가 없습니다.")
    else:
        defect_counts = (
            ng_only[ng_only["defect_type"] != "None"]["defect_type"]
            .value_counts()
            .rename_axis("불량 유형")
            .to_frame("건수")
        )
        st.bar_chart(defect_counts, color="#E74C3C")

st.divider()

# --- 하단: 최근 검사 결과 10건 테이블 ---
st.subheader("📋 최근 검사 결과 (최신 10건)")

recent_df = (
    df_filtered.sort_values(by="inspection_date", ascending=False)
    .head(10)
    .reset_index(drop=True)
)


# OK / NG 시각적 구분을 위한 스타일 함수
def highlight_result(val):
    if val == "NG":
        return "background-color: #FADBD8; color: #922B21; font-weight: bold;"
    elif val == "OK":
        return "background-color: #D4EFDF; color: #1E8449; font-weight: bold;"
    return ""


styled_df = recent_df.style.map(highlight_result, subset=["result"]).format({"confidence": "{:.2f}"})
st.dataframe(styled_df, use_container_width=True)
