#!/bin/bash
# Rebuild the Villager Event mods and list the output files that changed.
set -e
ROOT=~/intel/aoe2-mods-ai/new_mandala
sums() { (cd "$ROOT/output/17_villager_event" && find . -type f \( -name '*.sld' -o -name '*.json' -o -name '*.jpg' \) -print0 | sort -z | xargs -0 md5sum); }
sums > /tmp/ve_before.md5
(cd "$ROOT/mandala" && .venv/bin/python scripts/villager_event_mods.py) | grep -v -e '_death' -e '_decay'
sums > /tmp/ve_after.md5
echo "--- output files changed:"
diff /tmp/ve_before.md5 /tmp/ve_after.md5 | grep '^>' || echo "(none)"
echo "--- the official mod's files:"
(cd "$ROOT/input/mods_official/2022_05_Villager_Vacation/official/60285_[Villager] Boxer Villagers" && find . -type f -print0 | sort -z | xargs -0 md5sum)
