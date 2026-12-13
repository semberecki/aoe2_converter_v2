#!/bin/sh
# Rebuild on super every mod that reads SLD files with flagged frames, with the fixed reader.
# Run from new_mandala/mandala:  sh ../experiments/2026-12-13_sld_previous_frame/rebuild_all.sh
# One log per step in ../experiments/2026-12-13_sld_previous_frame/logs; a failing step does not stop the rest.
L=../experiments/2026-12-13_sld_previous_frame/logs
mkdir -p $L
PY=.venv/bin/python
step() {
    name=$1; shift
    start=$(date +%s)
    if "$@" > $L/$name.log 2>&1; then r=ok; else r="FAILED ($?)"; fi
    echo "$name: $r in $(( $(date +%s) - start )) s"
}
step 01_mangonel          $PY scripts/mangonel_range.py
step 02_unit_icons        $PY scripts/unit_icons.py
step 03_stand_ins         $PY scripts/stand_in_animals.py
step 04_golden_sheep      $PY scripts/golden_sheep_icons.py
step 05_animal_mod        $PY scripts/animal_mod.py
step 06_priest_sunbeam    $PY scripts/priest_sunbeam_mod.py
step 07_villager_event    $PY scripts/villager_event_mods.py
step 08_foundations       $PY scripts/foundation_labels.py
step 09_short_walls       $PY scripts/short_walls.py
step 10_fish_border       $PY scripts/fish_border.py
step 11_unit_conversions  $PY scripts/unit_conversions.py
step 12_units_mods        $PY scripts/units_mods.py --data ../input/game/17_villager_event/empires2_x2_p1.dat
step 13_mameluke          $PY scripts/mameluke_heroes.py
step 14_mule_cart         $PY scripts/mule_cart_smaller.py
step 15_laser_v3          $PY scripts/laser_arrows_v3.py
step 16_laser_v4          $PY scripts/laser_scimitar.py build
step 17_official_fixed    $PY scripts/official_mods_fixed.py
