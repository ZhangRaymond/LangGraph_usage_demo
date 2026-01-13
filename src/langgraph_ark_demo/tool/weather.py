from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from langchain_core.tools import tool


def _get_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "langgraph-ark-demo/0.1"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = resp.read().decode("utf-8")
    return json.loads(data)


@tool
def get_weather(city: str) -> str:
    """按城市名查询当前天气（无需 API Key）。"""
    raw = (city or "").strip()
    if not raw:
        return "请提供城市名，例如：北京 / 上海 / Shenzhen / San Francisco"

    geo_qs = urllib.parse.urlencode(
        {"name": raw, "count": 1, "language": "zh", "format": "json"}
    )
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?{geo_qs}"

    try:
        geo = _get_json(geo_url)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        return f"查询失败：地理编码服务不可用（{e}）"

    results = geo.get("results") or []
    if not results:
        return f"未找到城市：{raw}"

    r0 = results[0]
    lat = r0.get("latitude")
    lon = r0.get("longitude")
    name = r0.get("name") or raw
    country = r0.get("country")
    admin1 = r0.get("admin1")
    if lat is None or lon is None:
        return f"查询失败：城市坐标缺失（{raw}）"

    forecast_qs = urllib.parse.urlencode(
        {"latitude": lat, "longitude": lon, "current_weather": "true", "timezone": "auto"}
    )
    forecast_url = f"https://api.open-meteo.com/v1/forecast?{forecast_qs}"

    try:
        w = _get_json(forecast_url)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        return f"查询失败：天气服务不可用（{e}）"

    cur = w.get("current_weather") or {}
    temperature = cur.get("temperature")
    windspeed = cur.get("windspeed")
    winddirection = cur.get("winddirection")
    weathercode = cur.get("weathercode")
    time = cur.get("time") or w.get("current_weather_time") or w.get("time")

    code_map: dict[int, str] = {
        0: "晴",
        1: "大致晴朗",
        2: "局部多云",
        3: "阴",
        45: "雾",
        48: "雾凇",
        51: "小毛毛雨",
        53: "中等毛毛雨",
        55: "强毛毛雨",
        61: "小雨",
        63: "中雨",
        65: "大雨",
        71: "小雪",
        73: "中雪",
        75: "大雪",
        80: "小阵雨",
        81: "中阵雨",
        82: "强阵雨",
        95: "雷暴",
    }

    place_parts = [name]
    if admin1:
        place_parts.append(admin1)
    if country:
        place_parts.append(country)
    place = "，".join(place_parts)

    desc = None
    if isinstance(weathercode, int) and weathercode in code_map:
        desc = code_map[weathercode]
    elif weathercode is not None:
        desc = f"天气码 {weathercode}"

    lines: list[str] = [f"城市：{place}"]
    if time:
        lines.append(f"时间：{time}")
    if temperature is not None:
        lines.append(f"气温：{temperature}°C")
    if windspeed is not None:
        line = f"风速：{windspeed} km/h"
        if winddirection is not None:
            line += f"，风向：{winddirection}°"
        lines.append(line)
    if desc:
        lines.append(f"天气：{desc}")
    return "\n".join(lines)
