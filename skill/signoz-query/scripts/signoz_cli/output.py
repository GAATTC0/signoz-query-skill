"""业务结果只输出一份 JSON，支持将完整结果保存到文件。"""

import json
from pathlib import Path


def emit(value, output_file=None):
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    if output_file:
        path = Path(output_file).expanduser().resolve()
        path.write_text(text + "\n", encoding="utf-8", newline="\n")
        data = value.get("data")
        summary = {"type": "array" if isinstance(data, list) else "object"}
        if isinstance(data, list):
            summary["items"] = len(data)
        elif isinstance(data, dict):
            summary["keys"] = list(data)
            summary["arrayItems"] = {key: len(items) for key, items in data.items() if isinstance(items, list)}
        print(json.dumps({"outputFile": str(path), "meta": value.get("meta", {}),
                          "summary": summary, "notes": value.get("notes", [])}, ensure_ascii=False))
    else:
        print(text)


def result(command, data, *, environment=None, notes=None, **meta):
    return {"data": data, "meta": {"command": command,
            **({"environment": environment} if environment else {}), **meta}, "notes": notes or []}
