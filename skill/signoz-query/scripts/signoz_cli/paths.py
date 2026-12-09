"""根据入口位置定位安装副本，不依赖当前目录。"""

from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[2]
