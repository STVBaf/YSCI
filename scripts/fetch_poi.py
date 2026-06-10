"""抓取 15 城 8 类 POI 数量，输出 data/poi_data.csv。

数据源：高德开放平台「搜索POI 2.0 - 关键字搜索」
  https://restapi.amap.com/v5/place/text
按城市 adcode 限定区域，读取返回 JSON 的 count 字段作为该类 POI 总数。

用法：
  1. 在高德开放平台申请 Web 服务 key（https://lbs.amap.com/）
  2. 设置环境变量后运行：
       export AMAP_KEY=你的key      # Windows bash 同样适用
       python scripts/fetch_poi.py
  （也可在项目根目录放 .env 文件，写 AMAP_KEY=xxx，本脚本会自动读取）

约 15 城 × 8 类 = 120 次请求，在免费额度内。失败的格子会标记并可重试。
"""
import os
import time
import csv

import requests

from cities import CITIES  # 同目录

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "poi_data.csv")
# 用 v3 接口：其 count 字段返回总匹配数（v5 的 count 仅为当前页条数）
ENDPOINT = "https://restapi.amap.com/v3/place/text"

# poi_data 列 -> 高德搜索关键词（用「|」可并列多个关键词提升召回）
CATEGORIES = {
    "subway": "地铁站",
    "hospital": "医院",
    "park": "公园",
    "mall": "购物中心|商场",
    "restaurant": "餐饮",
    "library": "图书馆",
    "gym": "健身房",
}
COLUMNS = ["city", "subway", "hospital", "park", "mall", "restaurant", "library", "gym"]

REQUEST_INTERVAL = 0.3  # 秒，避免触发 QPS 限制
RETRY = 2


def load_key():
    key = os.environ.get("AMAP_KEY")
    if key:
        return key.strip()
    env_path = os.path.join(ROOT, ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("AMAP_KEY"):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(
        "未找到高德 key。请先 `export AMAP_KEY=你的key`，或在项目根目录建 .env 写 AMAP_KEY=xxx"
    )


DISTRICT_API = "https://restapi.amap.com/v3/config/district"
COUNT_CAP = 600  # v3 place/text 的 count 上限；达到即可能被截断
# 这些类目即使整市 count 未达上限，整市接口对泛关键词也会压低返回，
# 必须按区累加才能得到有区分度的真实量级。
FORCE_DRILL = {"restaurant"}


def list_districts(key, adcode):
    """返回某城下辖区县级 (name, adcode) 列表。subdistrict=2 + 递归，
    兼容直辖市（北京/上海/重庆/天津需穿透"市辖区"中间层）。"""
    params = {"key": key, "keywords": adcode, "subdistrict": "2",
              "extensions": "base", "filter": adcode}
    r = requests.get(DISTRICT_API, params=params, timeout=10)
    data = r.json()
    out = []

    def walk(node):
        for s in node.get("districts", []):
            if s.get("level") == "district":
                out.append((s["name"], s["adcode"]))
            walk(s)

    if data.get("status") == "1" and data.get("districts"):
        walk(data["districts"][0])
    # 兜底：个别城市取不到区县时，退化为整市查询
    return out or [(None, adcode)]


def fetch_count(key, adcode, keywords):
    """返回某行政区某类 POI 的 count；失败返回 None。"""
    params = {"key": key, "keywords": keywords, "city": adcode,
              "citylimit": "true", "offset": "1", "page": "1"}
    for attempt in range(RETRY + 1):
        try:
            r = requests.get(ENDPOINT, params=params, timeout=10)
            data = r.json()
            if data.get("status") == "1":
                return int(data.get("count", 0))
            print(f"  [warn] {keywords}@{adcode} -> {data.get('info')} ({data.get('infocode')})")
        except (requests.RequestException, ValueError) as e:
            print(f"  [warn] 请求异常 {keywords}@{adcode}: {e}")
        time.sleep(REQUEST_INTERVAL * (attempt + 1))
    return None


def city_total(key, city, kw, force_drill=False):
    """先整市查 count；若达到上限（被截断）或强制下钻，则按区县累加。
    返回 (total, saturated_districts)。"""
    whole = fetch_count(key, city["adcode"], kw)
    time.sleep(REQUEST_INTERVAL)
    if whole is None:
        return None, []
    if whole < COUNT_CAP and not force_drill:
        return whole, []   # 未饱和且无需强制下钻，整市值即真实总数

    # 饱和 -> 按区累加
    dists = list_districts(key, city["adcode"])
    time.sleep(REQUEST_INTERVAL)
    total, ok, sat = 0, False, []
    for dname, dcode in dists:
        cnt = fetch_count(key, dcode, kw)
        time.sleep(REQUEST_INTERVAL)
        if cnt is None:
            continue
        ok = True
        total += cnt
        if cnt >= COUNT_CAP:
            sat.append(dname or city["name"])
    return (total if ok else whole), sat


def main():
    key = load_key()
    rows = []
    saturated = []  # (city, category, 仍饱和的区) —— 计数可能仍偏低
    for c in CITIES:
        row = {"city": c["name"]}
        print(f"抓取 {c['name']} ({c['adcode']}) ...")
        for col, kw in CATEGORIES.items():
            total, sat = city_total(key, c, kw, force_drill=col in FORCE_DRILL)
            row[col] = total if total is not None else ""
            if sat:
                saturated.append((c["name"], col, sat))
        rows.append(row)
        print(f"  {row}")

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    blanks = [(r["city"], col) for r in rows for col in COLUMNS[1:] if r[col] == ""]
    print(f"\n已写出 {OUT}，共 {len(rows)} 行")
    if blanks:
        print(f"以下格子抓取失败，建议重跑：{blanks}")
    if saturated:
        print(f"以下区×类达到 {COUNT_CAP} 上限，计数可能偏低（共 {len(saturated)} 处）：{saturated[:20]}")


if __name__ == "__main__":
    main()
