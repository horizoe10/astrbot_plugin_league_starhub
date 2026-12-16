"""One-time move of config and data from the former plugin ID."""

import json

from lolhelper import LEGACY_PLUGIN_NAME
from lolhelper.migrate import MARKER, migrate_legacy_plugin


class _Config(dict):
    def __init__(self, path, values):
        super().__init__(values)
        self.config_path = str(path)

    def save_config(self):
        open(self.config_path, "w", encoding="utf-8").write(json.dumps(self))


def test_legacy_config_and_data_move_once(tmp_path):
    config_dir, plugin_data = tmp_path / "config", tmp_path / "plugin_data"
    config_dir.mkdir()
    old_data = plugin_data / LEGACY_PLUGIN_NAME
    (old_data / "art_cache").mkdir(parents=True)
    (old_data / "state.json").write_text('{"bindings": 1}', encoding="utf-8")
    (old_data / "art_cache" / "a.jpg").write_bytes(b"x")
    (config_dir / f"{LEGACY_PLUGIN_NAME}_config.json").write_text(
        json.dumps({"output": {"default_mode": "text", "gone": 1}, "removed_group": {"a": 1}}), encoding="utf-8")
    new_data = plugin_data / "astrbot_plugin_league_starhub"
    new_data.mkdir()
    config = _Config(config_dir / "astrbot_plugin_league_starhub_config.json", {"output": {"default_mode": "image", "image_quality": 85}})

    assert migrate_legacy_plugin(config, new_data) == ["config", "data"]
    assert config == {"output": {"default_mode": "text", "image_quality": 85}}  # old values win, unknown keys dropped
    assert json.loads(open(config.config_path, encoding="utf-8").read()) == config
    assert (new_data / "state.json").read_text(encoding="utf-8") == '{"bindings": 1}'
    assert (new_data / "art_cache" / "a.jpg").exists() and (old_data / "state.json").exists()

    (new_data / "state.json").write_text('{"bindings": 2}', encoding="utf-8")
    assert migrate_legacy_plugin(config, new_data) == [] and (new_data / MARKER).exists()
    assert (new_data / "state.json").read_text(encoding="utf-8") == '{"bindings": 2}'  # not overwritten again


def test_fresh_install_has_nothing_to_migrate(tmp_path):
    new_data = tmp_path / "plugin_data" / "astrbot_plugin_league_starhub"
    config = _Config(tmp_path / "astrbot_plugin_league_starhub_config.json", {"a": 1})
    assert migrate_legacy_plugin(config, new_data) == []
