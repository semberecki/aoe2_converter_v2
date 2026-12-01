from aoe1_converter.globals import DIR_PATH

IMAGES_DEBUG = DIR_PATH + "aoe2_output/debug/"
SLX_DEBUG = DIR_PATH + "aoe2_output/debug/debug.slx"


class legion:
    aoe1x1_slx = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x1.slx"
    aoe1x2_slx = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x2.slx"
    aoe1x4_slx = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x4.slx"
    aoe2x2_slx = DIR_PATH + "legion-aoe2_slx_output/u_inf_champion_idleA_x2.slx"

    aoe1x1_path = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x1/"
    aoe1x2_path = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x2/"
    aoe1x4_path = DIR_PATH + "legion-aoe1/u_all_longsword_idleA_x4/"

    aoe2x2_output_path = DIR_PATH + "aoe2_output/legion/"
    aoe2x2_output_slx = DIR_PATH + "aoe2_output/legion/u_all_longsword_idleA_x4.slx"

    expanded_aoe2x2_output_path = DIR_PATH + "aoe2_output/legion_expanded/"
    expanded_output_slx = DIR_PATH + "aoe2_output/legion_expanded/u_all_longsword_idleA_x4.slx"


class phalanx:
    INPUT_UNIT_DIR = DIR_PATH + "phalanx-aoe1/"
    OUTPUT_UNIT_DIR = DIR_PATH + "aoe2_output/phalanx/"

    idle_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_phalanx_idleA_x4/u_all_phalanx_idleA_x4.slx"
    idle_aoe1x4_images_path = INPUT_UNIT_DIR + "idle/u_all_phalanx_idleA_x4/"

    idle_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "idle"
    idle_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "u_all_phalanx_idleA_x2.slx"

    attack_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_phalanx_attackA_x4/u_all_phalanx_attackA_x4.slx"
    attack_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_phalanx_attackA_x4/"

    attack_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "attack"
    attack_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "attack/u_all_phalanx_attackA_x2.slx"

    death_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_phalanx_deathA_x4/u_all_phalanx_deathA_x4.slx"
    death_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_phalanx_deathA_x4/"

    death_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "death"
    death_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "death/u_all_phalanx_deathA_x2.slx"

    walk_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_phalanx_walkA_x4/u_all_phalanx_walkA_x4.slx"
    walk_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_phalanx_walkA_x4/"

    walk_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "walk"
    walk_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "walk/u_all_phalanx_walkA_x2.slx"

    decay_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_phalanx_decayA_x4/u_all_phalanx_decayA_x4.slx"
    decay_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_phalanx_decayA_x4/"

    decay_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "decay"
    decay_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "decay/u_all_phalanx_decayA_x2.slx"


    decay_aoe1x4_slx_org = INPUT_UNIT_DIR + "decay_org/extracted/u_all_phalanx_decayA_x4.slx"
    decay_aoe1x4_images_path_org = INPUT_UNIT_DIR + "decay_org/extracted/"

    decay_aoe2x2_output_image_path_org = OUTPUT_UNIT_DIR + "decay_org"
    decay_aoe2x2_output_slx_org = OUTPUT_UNIT_DIR + "decay_org/u_all_phalanx_decayA_x2.slx"


class hoplite:
    INPUT_UNIT_DIR = DIR_PATH + "hoplite/"
    OUTPUT_UNIT_DIR = DIR_PATH + "aoe2_output/hoplite/"

    idle_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_hoplite_idleA_x4/u_all_hoplite_idleA_x4.slx"
    idle_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_hoplite_idleA_x4/"

    idle_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "idle"
    idle_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "idle/u_all_hoplite_idleA_x2.slx"

    attack_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_hoplite_attackA_x4/u_all_hoplite_attackA_x4.slx"
    attack_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_hoplite_attackA_x4/"

    attack_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "attack"
    attack_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "attack/u_all_hoplite_attackA_x2.slx"

    death_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_hoplite_deathA_x4/u_all_hoplite_deathA_x4.slx"
    death_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_hoplite_deathA_x4/"

    death_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "death"
    death_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "death/u_all_hoplite_deathA_x2.slx"

    walk_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_hoplite_walkA_x4/u_all_hoplite_walkA_x4.slx"
    walk_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_hoplite_walkA_x4/"

    walk_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "walk"
    walk_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "walk/u_all_hoplite_walkA_x2.slx"

    decay_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_hoplite_decayA_x4/u_all_hoplite_decayA_x4.slx"
    decay_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_hoplite_decayA_x4/"


class composite:
    INPUT_UNIT_DIR = DIR_PATH + "composite-aoe1/"
    OUTPUT_UNIT_DIR = DIR_PATH + "aoe2_output/composite/"

    idle_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_composite_bowman_idleA_x4/u_all_composite_bowman_idleA_x4.slx"
    idle_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_composite_bowman_idleA_x4/"

    idle_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "idle"
    idle_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "idle/u_all_composite_bowman_idleA_x2.slx"

    attack_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_composite_bowman_attackA_x4/u_all_composite_bowman_attackA_x4.slx"
    attack_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_composite_bowman_attackA_x4/"

    attack_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "attack"
    attack_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "attack/u_all_composite_bowman_attackA_x2.slx"

    death_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_composite_bowman_deathC_x4/u_all_composite_bowman_deathC_x4.slx"
    death_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_composite_bowman_deathC_x4/"

    death_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "death"
    death_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "death/u_all_composite_bowman_deathC_x2.slx"

    walk_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_composite_bowman_walkA_x4/u_all_composite_bowman_walkA_x4.slx"
    walk_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_composite_bowman_walkA_x4/"

    walk_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "walk"
    walk_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "walk/u_all_composite_bowman_walkA_x2.slx"

    decay_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_composite_bowman_decayC_x4/u_all_composite_bowman_decayC_x4.slx"
    decay_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_composite_bowman_decayC_x4/"

    decay_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "decay"
    decay_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "decay/u_all_composite_bowman_decayC_x2.slx"

class bowman:
    INPUT_UNIT_DIR = DIR_PATH + "composite-aoe1-other-archers/"
    OUTPUT_UNIT_DIR = DIR_PATH + "aoe2_output/bowman/"

    idle_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_bowman_idleA_x4/u_all_bowman_idleA_x4.slx"
    idle_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_bowman_idleA_x4/"

    idle_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "idle"
    idle_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "idle/u_all_bowman_idleA_x2.slx"

    attack_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_bowman_attackA_x4/u_all_bowman_attackA_x4.slx"
    attack_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_bowman_attackA_x4/"

    attack_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "attack"
    attack_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "attack/u_all_bowman_attackA_x2.slx"

    death_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_bowman_deathA_x4/u_all_bowman_deathA_x4.slx"
    death_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_bowman_deathA_x4/"

    death_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "death"
    death_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "death/u_all_bowman_deathA_x2.slx"

    walk_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_bowman_walkA_x4/u_all_bowman_walkA_x4.slx"
    walk_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_bowman_walkA_x4/"

    walk_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "walk"
    walk_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "walk/u_all_bowman_walkA_x2.slx"

    decay_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_bowman_decayA_x4/u_all_bowman_decayA_x4.slx"
    decay_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_bowman_decayA_x4/"

    decay_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "decay"
    decay_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "decay/u_all_bowman_decayA_x2.slx"

class improved:
    
    INPUT_UNIT_DIR = DIR_PATH + "composite-aoe1-other-archers/"
    OUTPUT_UNIT_DIR = DIR_PATH + "aoe2_output/improved/"
    
    idle_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_improved_bowman_idleA_x4/u_all_improved_bowman_idleA_x4.slx"
    idle_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_improved_bowman_idleA_x4/"

    idle_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "idle"
    idle_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "idle/u_all_improved_bowman_idleA_x2.slx"

    attack_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_improved_bowman_attackA_x4/u_all_improved_bowman_attackA_x4.slx"
    attack_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_improved_bowman_attackA_x4/"

    attack_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "attack"
    attack_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "attack/u_all_improved_bowman_attackA_x2.slx"

    death_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_improved_bowman_deathB_x4/u_all_improved_bowman_deathB_x4.slx"
    death_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_improved_bowman_deathB_x4/"

    death_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "death"
    death_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "death/u_all_improved_bowman_deathB_x2.slx"

    walk_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_improved_bowman_walkA_x4/u_all_improved_bowman_walkA_x4.slx"
    walk_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_improved_bowman_walkA_x4/"

    walk_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "walk"
    walk_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "walk/u_all_improved_bowman_walkA_x2.slx"

    decay_aoe1x4_slx = INPUT_UNIT_DIR + "u_all_improved_bowman_decayB_x4/u_all_improved_bowman_decayB_x4.slx"
    decay_aoe1x4_images_path = INPUT_UNIT_DIR + "u_all_improved_bowman_decayB_x4/"

    decay_aoe2x2_output_image_path = OUTPUT_UNIT_DIR + "decay"
    decay_aoe2x2_output_slx = OUTPUT_UNIT_DIR + "decay/u_all_improved_bowman_decayB_x2.slx"
