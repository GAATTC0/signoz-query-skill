"""构造 span、Trace 和日志行查询。"""

from ..errors import CliError
from .filters import expression, field, order


def envelope(spec, window, request_type, query_type="builder_query"):
    return {"schemaVersion": "v1", "start": window["start"], "end": window["end"],
            "requestType": request_type, "compositeQuery": {"queries": [{"type": query_type, "spec": spec}]},
            "formatOptions": {"formatTableResultForUI": False, "fillGaps": False}, "variables": {}}


def build(signal, args, window):
    spec = {"name": "A", "signal": signal, "disabled": False,
            "filter": {"expression": expression(signal, args)}, "limit": args["limit"],
            "offset": args.get("offset", 0), "having": {"expression": ""}}
    request_type = args.get("requestType", "raw")
    if args.get("orderBy") or request_type == "raw":
        first = order(args.get("orderBy", "timestamp desc"))
        spec["order"] = [first]
        if signal == "logs" and first["key"]["name"] != "id":
            spec["order"].append({"key": {"name": "id"}, "direction": first["direction"]})
    if args.get("selectFields"):
        selected = [field(name, signal) for name in args["selectFields"]]
        if len(selected) > 50 or len({f["name"] for f in selected}) != len(selected):
            raise CliError("INVALID_ARGUMENT", "最多选择 50 个不重名的字段")
        spec["selectFields"] = selected
    if args.get("source"):
        spec["source"] = args["source"]
    return envelope(spec, window, request_type, args.get("queryType", "builder_query"))
