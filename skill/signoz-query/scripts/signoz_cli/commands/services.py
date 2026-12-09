"""服务接口使用纳秒字符串，并在本地稳定排序和分页。"""

from ..errors import CliError
from ..output import result
from ..querybuilder.time_window import resolve


def execute(command, args, client, environment):
    window = resolve(args, "6h")
    payload = client.request("POST", "/api/v2/services", json={
        "start": str(window["start"] * 1_000_000), "end": str(window["end"] * 1_000_000)})
    services = payload.get("data")
    if not isinstance(services, list):
        raise CliError("UPSTREAM_ERROR", "服务响应缺少 data 数组")
    services.sort(key=lambda service: service.get("serviceName", ""))
    limit, offset = min(args["limit"], 1000), args["offset"]
    page = services[offset:offset + limit]
    more = offset + len(page) < len(services)
    notes = ["返回时间窗口内活跃的 Trace 服务；耗时、百分比及速率保留后端字段和单位。"]
    if limit != args["limit"]:
        notes.append("limit 已限制为 1000。")
    return result(command, page, environment=environment, notes=notes, window=window, limit=limit,
                  offset=offset, returned=len(page), total=len(services),
                  pagination={"hasMore": more, "nextOffset": offset + len(page) if more else None})
