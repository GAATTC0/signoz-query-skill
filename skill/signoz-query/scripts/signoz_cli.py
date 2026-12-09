"""独立入口：先检查运行时，再按需导入命令依赖。"""

import json
import sys


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if not (3, 11) <= sys.version_info[:2] < (3, 15):
        print(json.dumps({"error": {"code": "RUNTIME_UNSUPPORTED", "message":
              "需要 Python 3.11–3.14", "details": {"version": sys.version.split()[0]}}},
              ensure_ascii=False), file=sys.stderr)
        return 5
    from signoz_cli.bootstrap import run
    return run(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
