"""保留多个聚合表达式、分组、步长与后置函数。"""

from ..errors import CliError
from .filters import expression, field, order
from .search import envelope
from .time_window import duration_seconds


def build(signal, args, window):
    spec = {"name": "A", "signal": signal, "disabled": False,
            "filter": {"expression": expression(signal, args)}, "limit": args["limit"], "offset": 0,
            "having": {"expression": args.get("having", "")},
            "aggregations": [{"expression": item} for item in args["aggregations"]],
            "order": [order(args.get("orderBy", args["aggregations"][0] + " desc"))]}
    if args.get("groupBy"):
        spec["groupBy"] = [field(name, signal) for name in args["groupBy"]]
    if args.get("stepInterval") is not None:
        raw = args["stepInterval"]
        try:
            step = int(raw)
        except ValueError:
            seconds = duration_seconds(raw)
            step = int(seconds)
            if seconds != step:
                raise CliError("INVALID_ARGUMENT", "stepInterval 需要整数秒")
        if step <= 0:
            raise CliError("INVALID_ARGUMENT", "stepInterval 需要正整数秒")
        spec["stepInterval"] = step
    for parameter in ("functions", "source"):
        if args.get(parameter):
            spec[parameter] = args[parameter]
    return envelope(spec, window, args["requestType"], args.get("queryType", "builder_query"))
