"""命令契约的唯一读取入口：参数归一化与 CLI 共用 JSON 定义。"""

import json
from pathlib import Path

from .errors import CliError
from .paths import SKILL_ROOT


def read_input(path):
    if not path:
        return {}
    import sys
    try:
        text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8-sig")
        value = json.loads(text)
    except (ValueError, OSError) as exc:
        raise CliError("INVALID_ARGUMENT", "无法读取 JSON 输入，请检查文件和 JSON 格式") from exc
    if not isinstance(value, dict):
        raise CliError("INVALID_ARGUMENT", "输入需要 JSON 对象")
    return value


def string_list(value, *, expressions=False):
    if isinstance(value, str):
        if value.lstrip().startswith("["):
            try:
                value = json.loads(value)
            except ValueError as exc:
                raise CliError("INVALID_ARGUMENT", "列表参数不是合法 JSON 数组") from exc
        else:
            value = [value] if expressions else value.split(",")
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise CliError("INVALID_ARGUMENT", "列表参数需要字符串数组")
    return [item.strip() for item in value if item.strip()]


class Catalog:
    """索引只载入摘要，详细契约按命令读取。"""

    def index(self):
        return json.loads((SKILL_ROOT / "metadata/index.json").read_text(encoding="utf-8"))

    def describe(self, command_id):
        item = next((item for item in self.index() if item["id"] == command_id), None)
        if item is None:
            raise CliError("INVALID_ARGUMENT", "未知命令", command=command_id)
        return json.loads((SKILL_ROOT / item["path"]).read_text(encoding="utf-8"))

    def normalize(self, definition, supplied):
        parameters = {p["name"]: p for p in definition["parameters"]}
        unknown = set(supplied) - parameters.keys()
        if unknown:
            raise CliError("INVALID_ARGUMENT", "输入包含未知参数", parameters=sorted(unknown))
        result = {}
        for name, parameter in parameters.items():
            value = supplied[name] if name in supplied else parameter.get("default")
            if value is None:
                if parameter.get("required"):
                    raise CliError("INVALID_ARGUMENT", "缺少必要参数", parameter=name)
                continue
            kind = parameter["type"]
            try:
                if kind == "integer":
                    if isinstance(value, bool) or (isinstance(value, float) and not value.is_integer()):
                        raise ValueError()
                    value = int(value)
                    if value < parameter.get("minimum", 0):
                        raise ValueError()
                elif kind == "boolean":
                    if not isinstance(value, bool):
                        if str(value).lower() not in ("true", "false"):
                            raise ValueError()
                        value = str(value).lower() == "true"
                elif kind == "array":
                    value = string_list(value, expressions=name == "aggregations")
                    if parameter.get("required") and not value:
                        raise ValueError()
                elif kind == "json":
                    value = json.loads(value) if isinstance(value, str) else value
                    if not isinstance(value, list) or not all(isinstance(f, dict) and f.get("name") for f in value):
                        raise ValueError()
                elif kind == "string":
                    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
                        raise ValueError()
                    value = str(value)
                    if parameter.get("required") and not value.strip():
                        raise ValueError()
                if "enum" in parameter and value not in parameter["enum"]:
                    raise ValueError()
            except (ValueError, TypeError, OverflowError) as exc:
                raise CliError("INVALID_ARGUMENT", "参数值不符合命令契约", parameter=name,
                               expected=parameter.get("enum", kind)) from exc
            result[name] = value
        return result
