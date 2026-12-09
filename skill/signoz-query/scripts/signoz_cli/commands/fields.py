"""字段名、字段值与完整性状态。"""

from ..errors import CliError
from ..output import result


def execute(command, args, client, environment):
    if args.get("queryType") == "builder_ai_query":
        raise CliError("UNSUPPORTED_FEATURE", "首版不支持 AI 字段接口", feature="builder_ai_query")
    params = {key: value for key, value in args.items() if key != "queryType"}
    payload = client.request("GET", "/api/v1/fields/" + command.split(".")[1], params=params)
    data = payload.get("data")
    if not isinstance(data, dict):
        raise CliError("UPSTREAM_ERROR", "字段响应缺少 data 对象")
    notes = ["字段元信息覆盖保留的数据，不受查询时间窗口限制。"]
    complete = data.get("complete")
    if complete is False:
        notes.append("后端截断了字段列表，请缩小 searchText／fieldContext 或提高 limit。")
    elif complete is None:
        notes.append("后端未提供 complete，列表完整性未知。")
    return result(command, data, environment=environment, notes=notes, complete=complete)
