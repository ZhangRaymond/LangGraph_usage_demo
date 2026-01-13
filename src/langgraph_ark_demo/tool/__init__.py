from __future__ import annotations

from .calculator import calculator
from .company_profile import top_internet_giant_profile
from .weather import get_weather


def all_tools():
    return [calculator, top_internet_giant_profile, get_weather]

