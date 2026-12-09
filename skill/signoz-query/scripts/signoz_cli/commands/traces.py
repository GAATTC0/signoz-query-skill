"""普通 span 搜索、聚合与单 Trace 层级整理。"""

import re
import time

from ..errors import CliError
from ..querybuilder.filters import literal
from . import query


def execute(command, args, client, environment):
    if command != "traces.get":
        return query.execute(command, args, client, environment)
    trace_id = args["traceId"]
    if not re.fullmatch(r"[0-9a-fA-F]{32}", trace_id):
        raise CliError("INVALID_ARGUMENT", "traceId 需要 32 位十六进制字符串")
    window = {"start": 1_000_000_000_000, "end": time.time_ns() // 1_000_000, "unit": "ms"}
    response = query.execute("traces.search", {"filter": "trace_id = " + literal(trace_id),
                             "limit": 1000, "requestType": "raw"}, client, environment, window=window)
    spans = response["data"]
    ids = {span["span_id"] for span in spans if span.get("span_id")}
    children = {span_id: [] for span_id in ids}
    roots = []
    for span in spans:
        span_id, parent = span.get("span_id"), span.get("parent_span_id")
        if span_id:
            if parent in ids and parent != span_id:
                children[parent].append(span_id)
            else:
                roots.append(span_id)
    response["data"] = {"traceId": trace_id, "spans": spans, "hierarchy": {"roots": roots, "children": children}}
    response["meta"]["command"] = command
    response["meta"]["possiblyTruncated"] = len(spans) >= 1000
    response["notes"].append("按 Trace ID 查找，最多返回 1000 个完整 span；缺失的父 span 作为层级根节点。")
    if args.get("includeSpans") is False:
        response["notes"].append("includeSpans 是兼容参数，不影响返回完整 span。")
    return response
