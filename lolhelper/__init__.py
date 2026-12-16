"""联盟星枢 (League Starhub) core for AstrBot.

The package is intentionally independent from AstrBot so it can be tested and
reused by the local HTTP API without a running bot.
"""

VERSION = "2.3.0"
PLUGIN_NAME = "astrbot_plugin_league_starhub"  # plugin ID: config file and data folder
LEGACY_PLUGIN_NAME = "astrbot_plugin_lolhelper"  # ID before 2.3: config and data are migrated from it
REPO_URL = "https://github.com/horizoe10/astrbot_plugin_league_starhub"
DISPLAY_NAME = "联盟星枢"  # Starhub series: <game> Starhub (Valorant Starhub, Delta Starhub…), IDs astrbot_plugin_<game>_starhub
SUBTITLE = "英雄联盟 · 云顶之弈助手"

