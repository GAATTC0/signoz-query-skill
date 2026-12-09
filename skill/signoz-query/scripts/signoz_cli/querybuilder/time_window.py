"""统一将相对窗口、RFC 3339 与数值时间转换为毫秒。"""

import re
import time
from datetime import datetime
from decimal import Decimal, InvalidOperation

from ..errors import CliError

DURATION = re.compile(r"(\d+(?:\.\d+)?)(ms|us|ns|s|m|h|d|w)")
UNITS = {"ns": Decimal("0.000000001"), "us": Decimal("0.000001"),
         "ms": Decimal("0.001"), "s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}


def duration_seconds(value):
    text = str(value)
    matches = list(DURATION.finditer(text))
    if not matches or "".join(m.group() for m in matches) != text:
        raise CliError("INVALID_ARGUMENT", "时间长度需要单位，例如 30m、2h、7d")
    seconds = sum((Decimal(m[1]) * UNITS[m[2]] for m in matches), Decimal(0))
    if seconds <= 0:
        raise CliError("INVALID_ARGUMENT", "时间长度必须大于零")
    return seconds


def timestamp_ms(value, now_ms):
    text = str(value).strip()
    if text == "now":
        return now_ms
    if text.startswith("now-"):
        return now_ms - int(duration_seconds(text[4:]) * 1000)
    try:
        numeric = Decimal(text)
    except InvalidOperation:
        try:
            instant = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if instant.tzinfo is None:
                raise ValueError()
            return int(instant.timestamp() * 1000)
        except ValueError as exc:
            raise CliError("INVALID_ARGUMENT", "时间需要带时区的 RFC 3339 或 Unix 时间戳") from exc
    if not numeric.is_finite():
        raise CliError("INVALID_ARGUMENT", "时间戳需要有限数值")
    if numeric < 100_000_000_000:
        numeric *= 1000
    elif numeric >= 100_000_000_000_000_000:
        numeric /= 1_000_000
    elif numeric >= 100_000_000_000_000:
        numeric /= 1000
    if numeric < 1_000_000_000_000:
        raise CliError("INVALID_ARGUMENT", "数值时间戳过早，请使用 RFC 3339 表达历史时间")
    return int(numeric)


def resolve(args, default_range="1h"):
    now = time.time_ns() // 1_000_000
    if args.get("end") is not None and args.get("start") is None:
        raise CliError("INVALID_ARGUMENT", "显式 end 需要同时提供 start")
    end = timestamp_ms(args["end"], now) if args.get("end") is not None else now
    start = timestamp_ms(args["start"], now) if args.get("start") is not None else end - int(duration_seconds(args.get("timeRange", default_range)) * 1000)
    if start < 0 or start >= end or end > now + 86_400_000:
        raise CliError("INVALID_ARGUMENT", "时间范围需要 0 <= start < end，且结束时间不能超过当前时间 24 小时")
    return {"start": start, "end": end, "unit": "ms"}
