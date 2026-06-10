"""补全 city_basic 的 metro_lines 列，输出到 data/city_basic.csv。

metro_lines 为各城市地铁运营线路数，口径：截至 2024 年底已开通载客运营
的地铁/市域快线线路条数（不含有轨电车）。属公开常识性数据，存在轻微口径
差异，作城市生活/成长指标的近似量级使用。

来源参考：中国城市轨道交通协会 2024 年度统计、各城市轨道交通维基条目。
"""
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "city_basic_15_with_industry.csv")
OUT = os.path.join(ROOT, "data", "city_basic.csv")

# 截至 2024 年底运营线路数（近似主流口径）
METRO_LINES = {
    "北京": 27, "上海": 20, "广州": 16, "深圳": 17, "杭州": 12,
    "南京": 13, "苏州": 8, "成都": 13, "重庆": 12, "武汉": 12,
    "西安": 10, "长沙": 7, "郑州": 10, "天津": 11, "青岛": 8,
}

df = pd.read_csv(SRC)
df["metro_lines"] = df["city"].map(METRO_LINES).astype("Int64")

missing = df[df["metro_lines"].isna()]["city"].tolist()
assert not missing, f"以下城市缺 metro_lines: {missing}"

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"已写出 {OUT}，共 {len(df)} 行")
print(df[["city", "metro_lines"]].to_string(index=False))
