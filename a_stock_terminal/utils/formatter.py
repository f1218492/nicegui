"""
数据格式化工具
"""
from typing import Any, Optional


def format_price(price: Any) -> str:
    """格式化价格"""
    if price is None or price == '' or (isinstance(price, float) and price != price):
        return '--'
    try:
        return f'{float(price):.2f}'
    except (ValueError, TypeError):
        return str(price)


def format_pct(pct: Any) -> str:
    """格式化百分比"""
    if pct is None or pct == '' or (isinstance(pct, float) and pct != pct):
        return '--'
    try:
        val = float(pct)
        sign = '+' if val > 0 else ''
        return f'{sign}{val:.2f}%'
    except (ValueError, TypeError):
        return str(pct)


def format_volume(volume: Any) -> str:
    """格式化成交量（手）"""
    if volume is None or volume == '' or (isinstance(volume, float) and volume != volume):
        return '--'
    try:
        val = float(volume)
        if val >= 100000000:
            return f'{val/100000000:.2f}亿'
        elif val >= 10000:
            return f'{val/10000:.2f}万'
        else:
            return f'{val:.0f}'
    except (ValueError, TypeError):
        return str(volume)


def format_amount(amount: Any) -> str:
    """格式化成交额（元）"""
    if amount is None or amount == '' or (isinstance(amount, float) and amount != amount):
        return '--'
    try:
        val = float(amount)
        if val >= 100000000:
            return f'{val/100000000:.2f}亿'
        elif val >= 10000:
            return f'{val/10000:.2f}万'
        else:
            return f'{val:.0f}'
    except (ValueError, TypeError):
        return str(amount)


def format_market_cap(cap: Any) -> str:
    """格式化市值（元）"""
    if cap is None or cap == '' or (isinstance(cap, float) and cap != cap):
        return '--'
    try:
        val = float(cap)
        if val >= 100000000:
            return f'{val/100000000:.2f}亿'
        else:
            return f'{val:.0f}'
    except (ValueError, TypeError):
        return str(cap)


def format_number(num: Any, decimals: int = 2) -> str:
    """格式化普通数字"""
    if num is None or num == '' or (isinstance(num, float) and num != num):
        return '--'
    try:
        return f'{float(num):.{decimals}f}'
    except (ValueError, TypeError):
        return str(num)
