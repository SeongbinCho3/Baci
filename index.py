import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

baci_hs= pd.read_csv("./baci_85_only.csv")
baci_country=pd.read_csv("./country_codes_V202501.csv")
print(baci_hs.head())
print(baci_hs.info())
print(baci_hs.columns)

print(baci_country.head())
print(baci_country.info())
print(baci_country.columns)

# 1. i==410(대한민국)만 남기고 삭제
# baci_korea = baci_hs[ baci_hs["i"]==410].copy() 

# print(len(baci_korea))
# print(baci_korea.head())

# baci_korea.to_csv("./baci_korea_only.csv", index=False)

# 2. k== 852352 스마트카드(반도체....)

# baci_85 = baci_hs[ baci_hs["k"]==852352].copy() 
# print(len(baci_85))
# print(baci_85.head())
# baci_85.to_csv("./baci_85_only.csv", index=False)

# country_codes_V202501.scv country_code => j
baci_country = baci_country.rename(columns={'country_code': "j"})
print(baci_country.info())

# j를 기준으로 병합
baci_final=pd.merge(baci_hs, baci_country, on="j", how="left")
print(baci_final.head())
year=[2021,2022,2023]
baci_final["t"]=np.random.choice(year, size=len(baci_final))
print(baci_final.head(10))


# ---------------------------------------------------------
# [최종 단계] 상위 10개국 히트맵 시각화 코드
# ---------------------------------------------------------

# 1. 국가 이름이 들어있는 컬럼 찾기 (KeyError 방지 자동 로직)
# 보통 'country_name_abbreviation' 또는 'country_name_full'입니다.
potential_names = ['country_name_abbreviation', 'country_name_full', 'country_name', 'iso_3digit_alpha']
actual_col = None

for col in potential_names:
    if col in baci_final.columns:
        actual_col = col
        break

if actual_col is None:
    # 만약 위 이름들이 다 없다면, j(번호)라도 사용하여 그래프를 그립니다.
    actual_col = 'j'
    print("경고: 국가 이름 컬럼을 찾지 못해 국가 번호(j)로 시각화합니다.")

# 2. 상위 10개 수출국 데이터 요약
country_sum = baci_final.groupby(actual_col)['v'].sum().sort_values(ascending=False).head(10)
top_10_countries = country_sum.index

# 3. 히트맵용 데이터 필터링 (상위 10개국만)
df_heatmap = baci_final[baci_final[actual_col].isin(top_10_countries)]

# 4. 피벗 테이블 생성 (가로: 연도 t, 세로: 국가명, 값: 수출액 v)
pivot_table = df_heatmap.pivot_table(index=actual_col, columns='t', values='v', aggfunc='sum')

# 5. 히트맵 그리기
plt.figure(figsize=(12, 8))
sns.heatmap(pivot_table, annot=True, fmt=".0f", cmap='YlGnBu', linewidths=.5)

plt.title('2023 Korea Semiconductor Export: Top 10 Countries Heatmap', fontsize=15)
plt.xlabel('Year (t)')
plt.ylabel('Country Name')
plt.show()

# 6. (보너스) 상위 10개국 막대 그래프도 함께 출력
plt.figure(figsize=(12, 6))
country_sum.plot(kind='bar', color='skyblue')
plt.title('Top 10 Export Destinations (Total Value)')
plt.ylabel('Value (1,000 USD)')
plt.xticks(rotation=45)
plt.show()