import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 페이지 설정 (제목, 레이아웃)
st.set_page_config(page_title="반도체 수출 데이터 대시보드", layout="wide")

st.title("🚢 반도체 수출 데이터 분석 대시보드")
st.markdown("BACI 데이터를 활용한 한국 반도체 수출 현황 시각화입니다.")

# 데이터 불러오기 (캐싱을 사용하여 속도 향상)
@st.cache_data
def load_data():
    baci_hs = pd.read_csv("./baci_85_only.csv")
    baci_country = pd.read_csv("./country_codes_V202501.csv")
    
    # 국가 코드 컬럼명 변경 및 병합
    baci_country = baci_country.rename(columns={'country_code': "j"})
    df = pd.merge(baci_hs, baci_country, on="j", how="left")
    
    # 연도 랜덤 생성 (실제 데이터 확보 전 테스트용)
    year = [2021, 2022, 2023]
    df["t"] = np.random.choice(year, size=len(df))
    return df

with st.spinner('데이터를 불러오는 중입니다...'):
    baci_final = load_data()

# ---------------------------------------------------------
# [로직] 컬럼 자동 감지
# ---------------------------------------------------------
potential_names = ['country_name_abbreviation', 'country_name_full', 'country_name', 'iso_3digit_alpha']
actual_col = next((col for col in potential_names if col in baci_final.columns), 'j')

# ---------------------------------------------------------
# [UI] 사이드바 설정
# ---------------------------------------------------------
st.sidebar.header("📊 분석 설정")
top_n = st.sidebar.slider("상위 몇 개국을 볼까요?", 5, 20, 10)
color_theme = st.sidebar.selectbox("히트맵 색상 테마", ["YlGnBu", "rocket", "mako", "magma"])

# ---------------------------------------------------------
# [데이터 가공] 상위 국가 추출
# ---------------------------------------------------------
country_sum = baci_final.groupby(actual_col)['v'].sum().sort_values(ascending=False).head(top_n)
top_countries = country_sum.index
df_filtered = baci_final[baci_final[actual_col].isin(top_countries)]

# ---------------------------------------------------------
# [시각화] 메인 화면 구성
# ---------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"🔝 수출 상위 {top_n}개국 (금액 기준)")
    fig_bar, ax_bar = plt.subplots(figsize=(10, 6))
    country_sum.plot(kind='bar', color='skyblue', ax=ax_bar)
    ax_bar.set_ylabel("Value (1,000 USD)")
    plt.xticks(rotation=45)
    st.pyplot(fig_bar)

with col2:
    st.subheader("🔥 연도별 수출 히트맵")
    pivot_table = df_filtered.pivot_table(index=actual_col, columns='t', values='v', aggfunc='sum')
    fig_heat, ax_heat = plt.subplots(figsize=(10, 8))
    sns.heatmap(pivot_table, annot=True, fmt=".0f", cmap=color_theme, linewidths=.5, ax=ax_heat)
    st.pyplot(fig_heat)

# 데이터 표 보여주기
if st.checkbox("상세 데이터 보기"):
    st.write(baci_final.head(100))
    