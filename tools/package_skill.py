"""打包源码与命令资源；可选更新安装副本，保留 config.json 和 .venv。"""

import argparse
import json
from pathlib import Path
import runpy
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/signoz-query"


def files():
    for name in ("SKILL.md", "LICENSE", "requirements.lock"):
        yield SKILL / name
    for directory, suffixes in (("scripts", {".py"}), ("metadata", {".json"}), ("references", {".md"})):
        for path in sorted((SKILL / directory).rglob("*")):
            if path.is_file() and path.suffix in suffixes and path.name not in ("config.json",) and "__pycache__" not in path.parts:
                yield path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install-to", type=Path, help="可选的 signoz-query 安装目录")
    args = parser.parse_args()
    # 根锁文件是唯一维护来源，发布时同步副本。
    shutil.copyfile(ROOT / "requirements.lock", SKILL / "requirements.lock")
    shutil.copyfile(ROOT / "LICENSE", SKILL / "LICENSE")
    version = runpy.run_path(str(SKILL / "scripts/signoz_cli/__init__.py"))["VERSION"]
    selected = list(files())
    destination = ROOT / "dist" / ("signoz-query-" + version + ".zip")
    destination.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in selected:
            archive.write(path, "signoz-query/" + path.relative_to(SKILL).as_posix())
    if args.install_to:
        install = args.install_to.expanduser().resolve()
        if install == SKILL.resolve():
            raise SystemExit("Install destination must differ from the source skill")
        for path in selected:
            target = install / path.relative_to(SKILL)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        # 清除旧版已退役资源与重复声明文件。
        for relative in ("data/docs.sqlite3", "data/source-manifest.json", "metadata/tools/docs-search.json", "references/docs-search.md",
                         "THIRD_PARTY_NOTICES.md"):
            (install / relative).unlink(missing_ok=True)
        data_directory = install / "data"
        if data_directory.is_dir() and not any(data_directory.iterdir()):
            data_directory.rmdir()
    print(json.dumps({"archive": str(destination), "files": len(selected),
                      "installedTo": str(args.install_to) if args.install_to else None}))


if __name__ == "__main__":
    main()
