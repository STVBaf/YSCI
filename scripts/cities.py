"""15 个目标城市的基础信息表，供各数据脚本复用。

字段说明：
- name:   城市名（与 city_basic / 各 csv 的 city 列一致）
- lng/lat: 城市中心经纬度（WGS84 近似，用于地图定位）
- adcode: 高德地图行政区编码（POI 搜索按城市码查询更准确）
- tier:   城市分级，"一线" / "新一线"（用于气泡图形状编码等）
"""

CITIES = [
    {"name": "北京", "lng": 116.407, "lat": 39.904, "adcode": "110000", "tier": "一线"},
    {"name": "上海", "lng": 121.474, "lat": 31.230, "adcode": "310000", "tier": "一线"},
    {"name": "广州", "lng": 113.264, "lat": 23.129, "adcode": "440100", "tier": "一线"},
    {"name": "深圳", "lng": 114.057, "lat": 22.543, "adcode": "440300", "tier": "一线"},
    {"name": "杭州", "lng": 120.155, "lat": 30.274, "adcode": "330100", "tier": "新一线"},
    {"name": "南京", "lng": 118.797, "lat": 32.060, "adcode": "320100", "tier": "新一线"},
    {"name": "苏州", "lng": 120.619, "lat": 31.299, "adcode": "320500", "tier": "新一线"},
    {"name": "成都", "lng": 104.066, "lat": 30.572, "adcode": "510100", "tier": "新一线"},
    {"name": "重庆", "lng": 106.551, "lat": 29.563, "adcode": "500000", "tier": "新一线"},
    {"name": "武汉", "lng": 114.305, "lat": 30.593, "adcode": "420100", "tier": "新一线"},
    {"name": "西安", "lng": 108.940, "lat": 34.341, "adcode": "610100", "tier": "新一线"},
    {"name": "长沙", "lng": 112.939, "lat": 28.228, "adcode": "430100", "tier": "新一线"},
    {"name": "郑州", "lng": 113.625, "lat": 34.747, "adcode": "410100", "tier": "新一线"},
    {"name": "天津", "lng": 117.201, "lat": 39.085, "adcode": "120000", "tier": "新一线"},
    {"name": "青岛", "lng": 120.383, "lat": 36.067, "adcode": "370200", "tier": "新一线"},
]

CITY_NAMES = [c["name"] for c in CITIES]


def get(name):
    for c in CITIES:
        if c["name"] == name:
            return c
    raise KeyError(name)
