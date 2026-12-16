"""Move settings and data from the plugin's former ID (astrbot_plugin_lolhelper) to the current one.

AstrBot keeps a plugin's config in data/config/<id>_config.json and its files in data/plugin_data/<id>.
After the ID changed, the first start copies both over once so bindings, subscriptions, group boards
and every setting carry on. The old files stay untouched as a backup.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from . import LEGACY_PLUGIN_NAME, PLUGIN_NAME

MARKER = ".migrated_from_" + LEGACY_PLUGIN_NAME


def _merge(target: dict, saved: dict) -> None:
    """Apply saved values onto the current config, keeping only keys the current schema still has."""
    for key, value in saved.items():
        if key not in target:
            continue
        if isinstance(target[key], dict) and isinstance(value, dict):
            _merge(target[key], value)
        else:
            target[key] = value


def _copy_missing(src: Path, dst: Path) -> int:
    copied = 0
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        out = dst / path.relative_to(src)
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, out)
        copied += 1
    return copied


def migrate_legacy_plugin(config: Any, data_dir: Path, logger: Any = None) -> list[str]:
    """Copy the old config and data once. Returns what was migrated ("config", "data")."""
    data_dir = Path(data_dir)
    marker = data_dir / MARKER
    if marker.exists():
        return []
    done: list[str] = []
    old_data = data_dir.parent / LEGACY_PLUGIN_NAME
    config_path = getattr(config, "config_path", None)
    old_config = Path(config_path).with_name(f"{LEGACY_PLUGIN_NAME}_config.json") if config_path else None
    try:
        if old_config and old_config.is_file():
            _merge(config, json.loads(old_config.read_text(encoding="utf-8-sig")))
            config.save_config()
            done.append("config")
        if old_data.is_dir() and _copy_missing(old_data, data_dir):
            done.append("data")
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(PLUGIN_NAME, encoding="utf-8")
    except Exception as exc:  # a failed copy retries on the next start
        if logger:
            logger.warning(f"[lolhelper] 从旧版插件 ID 迁移配置和数据失败，下次启动重试：{exc}")
        return done
    if done and logger:
        logger.info(f"[lolhelper] 已从 {LEGACY_PLUGIN_NAME} 迁移：{'、'.join(done)}")
    return done
