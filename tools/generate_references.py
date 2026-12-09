"""从命令定义生成 schema、索引、参数表和示例，合并独立维护的调查说明。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/signoz-query"


def schema(parameter):
    kind = parameter["type"]
    shape = {"type": "array" if kind == "json" else kind, "description": parameter["description"]}
    if kind == "array":
        shape["items"] = {"type": "string"}
    if kind == "json":
        shape["items"] = {"type": "object", "required": ["name"], "properties": {
            "name": {"type": "string"}, "args": {"type": "array", "items": {"type": "object"}}}}
    for name in ("default", "enum", "minimum"):
        if name in parameter:
            shape[name] = parameter[name]
    if parameter.get("accepts"):
        shape["type"] = parameter["accepts"]
    return shape


def main():
    index = []
    reference_root = SKILL / "references"
    reference_root.mkdir(parents=True, exist_ok=True)
    for path in sorted((SKILL / "metadata/tools").glob("*.json")):
        definition = json.loads(path.read_text(encoding="utf-8"))
        definition["inputSchema"] = {"type": "object", "additionalProperties": False,
            "properties": {p["name"]: schema(p) for p in definition["parameters"]},
            "required": [p["name"] for p in definition["parameters"] if p.get("required")]}
        path.write_text(json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        index.append({"id": definition["id"], "summary": definition["summary"],
                      "path": "metadata/tools/" + path.name})
        lines = ["# " + definition["summary"], "", "命令：" + " ".join(definition["command"]), "",
                 "需要环境：" + ("是，显式传 --env" if definition["requiresEnvironment"] else "否"), "",
                 "## 参数", "", "| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |",
                 "| --- | --- | --- | --- | --- |"]
        for p in definition["parameters"]:
            default = "必填" if p.get("required") else json.dumps(p.get("default"), ensure_ascii=False)
            lines.append(f"| {p['name']} | {p['flag']} | {p['type']} | {default} | {p['description']} |")
        lines.extend(["", "--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。",
                      "布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。", "", "## 示例", ""])
        for example in definition["examples"]:
            lines.extend([example["description"], "", "```json", json.dumps(example["input"], ensure_ascii=False, indent=2), "```", ""])
        guidance = ROOT / "tools/reference-notes" / (path.stem + ".md")
        if guidance.exists():
            lines.extend(["## 查询指引", "", guidance.read_text(encoding="utf-8").strip(), ""])
        (SKILL / definition["reference"]).write_text("\n".join(lines), encoding="utf-8", newline="\n")
    (SKILL / "metadata/index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"commands": len(index), "references": len(index)}))


if __name__ == "__main__":
    main()
