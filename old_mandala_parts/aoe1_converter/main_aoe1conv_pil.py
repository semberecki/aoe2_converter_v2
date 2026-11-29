import glob
import os
import re

from aoe1_converter.boar import expand_images_and_slx_boar
from aoe1_converter.boar_multi_icon import expand_images_and_slx_boar_multi
from aoe1_converter.boar_sld_converter import expand_images_and_slx_boar_sld
from aoe1_converter.expand_image import expand_images_and_slx
from aoe1_converter.bushes import expand_images_and_slx_bush, expand_images_and_slx_bush_scale
from aoe1_converter.mandala2 import expand_images_and_slx_mandala
from aoe1_converter.mandala2_chicken_herd import expand_images_and_slx_mandala_chicken_herd_sld
from aoe1_converter.mandala2_farms_folwark import expand_images_and_slx_farms_folwark
from aoe1_converter.mandala2_farms_mill import expand_images_and_slx_farms_mill
from aoe1_converter.mandala2_farms_tc import expand_images_and_slx_farms_tc
from aoe1_converter.mandala2_mame import expand_images_and_slx_mandala_mame
from aoe1_converter.mandala2_mame_sld import expand_images_and_slx_mandala_mame_sld
from aoe1_converter.mandala2_onager import expand_images_and_slx_mandala_onager
from aoe1_converter.mandala2_priest import expand_images_and_slx_mandala_priest
from aoe1_converter.mandala2_treb import expand_images_and_slx_mandala_treb
from aoe1_converter.photon import expand_images_and_slx_photon
from aoe1_converter.units import legion, phalanx, SLX_DEBUG, IMAGES_DEBUG, composite, bowman, improved, hoplite
from aoe1_converter.walls import expand_images_and_slx_wall


def process_legion_idle():
    expand_images_and_slx(legion.aoe1x4_slx, legion.expanded_output_slx, legion.aoe2x2_output_slx,
                          legion.aoe1x4_path, legion.expanded_aoe2x2_output_path, legion.aoe2x2_output_path,
                          threshold1=200, threshold2=200)


def process_phalanx_idle():
    expand_images_and_slx(phalanx.idle_aoe1x4_slx, None, phalanx.idle_aoe2x2_output_slx,
                          phalanx.idle_aoe1x4_images_path, None, phalanx.idle_aoe2x2_output_image_path)

def process_phalanx_attack():
    expand_images_and_slx(phalanx.attack_aoe1x4_slx, SLX_DEBUG, phalanx.attack_aoe2x2_output_slx,
                          phalanx.attack_aoe1x4_images_path, IMAGES_DEBUG, phalanx.attack_aoe2x2_output_image_path)

def process_phalanx_death():
    expand_images_and_slx(phalanx.death_aoe1x4_slx, SLX_DEBUG, phalanx.death_aoe2x2_output_slx,
                          phalanx.death_aoe1x4_images_path, IMAGES_DEBUG, phalanx.death_aoe2x2_output_image_path)

def process_phalanx_decay():
    expand_images_and_slx(phalanx.decay_aoe1x4_slx, SLX_DEBUG, phalanx.decay_aoe2x2_output_slx,
                          phalanx.decay_aoe1x4_images_path, IMAGES_DEBUG, phalanx.decay_aoe2x2_output_image_path)

def process_phalanx_decay_org():
    expand_images_and_slx(phalanx.decay_aoe1x4_slx_org, SLX_DEBUG, phalanx.decay_aoe2x2_output_slx_org,
                          phalanx.decay_aoe1x4_images_path_org, IMAGES_DEBUG, phalanx.decay_aoe2x2_output_image_path_org)

def process_phalanx_walk():
    expand_images_and_slx(phalanx.walk_aoe1x4_slx, SLX_DEBUG, phalanx.walk_aoe2x2_output_slx,
                          phalanx.walk_aoe1x4_images_path, IMAGES_DEBUG, phalanx.walk_aoe2x2_output_image_path)


def process_composite_idle():
    expand_images_and_slx(composite.idle_aoe1x4_slx, None, composite.idle_aoe2x2_output_slx,
                          composite.idle_aoe1x4_images_path, None, composite.idle_aoe2x2_output_image_path)

def process_composite_attack():
    expand_images_and_slx(composite.attack_aoe1x4_slx, SLX_DEBUG, composite.attack_aoe2x2_output_slx,
                          composite.attack_aoe1x4_images_path, IMAGES_DEBUG, composite.attack_aoe2x2_output_image_path)

def process_composite_death():
    expand_images_and_slx(composite.death_aoe1x4_slx, SLX_DEBUG, composite.death_aoe2x2_output_slx,
                          composite.death_aoe1x4_images_path, IMAGES_DEBUG, composite.death_aoe2x2_output_image_path)

def process_composite_decay():
    expand_images_and_slx(composite.decay_aoe1x4_slx, SLX_DEBUG, composite.decay_aoe2x2_output_slx,
                          composite.decay_aoe1x4_images_path, IMAGES_DEBUG, composite.decay_aoe2x2_output_image_path)

def process_composite_walk():
    expand_images_and_slx(composite.walk_aoe1x4_slx, SLX_DEBUG, composite.walk_aoe2x2_output_slx,
                          composite.walk_aoe1x4_images_path, IMAGES_DEBUG, composite.walk_aoe2x2_output_image_path)


def process_hoplite_idle():
    expand_images_and_slx(hoplite.idle_aoe1x4_slx, None, hoplite.idle_aoe2x2_output_slx,
                          hoplite.idle_aoe1x4_images_path, None, hoplite.idle_aoe2x2_output_image_path)

def process_hoplite_attack():
    expand_images_and_slx(hoplite.attack_aoe1x4_slx, SLX_DEBUG, hoplite.attack_aoe2x2_output_slx,
                          hoplite.attack_aoe1x4_images_path, IMAGES_DEBUG, hoplite.attack_aoe2x2_output_image_path)

def process_hoplite_death():
    expand_images_and_slx(hoplite.death_aoe1x4_slx, SLX_DEBUG, hoplite.death_aoe2x2_output_slx,
                          hoplite.death_aoe1x4_images_path, IMAGES_DEBUG, hoplite.death_aoe2x2_output_image_path)


def process_hoplite_walk():
    expand_images_and_slx(hoplite.walk_aoe1x4_slx, SLX_DEBUG, hoplite.walk_aoe2x2_output_slx,
                          hoplite.walk_aoe1x4_images_path, IMAGES_DEBUG, hoplite.walk_aoe2x2_output_image_path)


def process_bowman_idle():
    expand_images_and_slx(bowman.idle_aoe1x4_slx, None, bowman.idle_aoe2x2_output_slx,
                          bowman.idle_aoe1x4_images_path, None, bowman.idle_aoe2x2_output_image_path)

def process_bowman_attack():
    expand_images_and_slx(bowman.attack_aoe1x4_slx, SLX_DEBUG, bowman.attack_aoe2x2_output_slx,
                          bowman.attack_aoe1x4_images_path, IMAGES_DEBUG, bowman.attack_aoe2x2_output_image_path)

def process_bowman_death():
    expand_images_and_slx(bowman.death_aoe1x4_slx, SLX_DEBUG, bowman.death_aoe2x2_output_slx,
                          bowman.death_aoe1x4_images_path, IMAGES_DEBUG, bowman.death_aoe2x2_output_image_path)

def process_bowman_decay():
    expand_images_and_slx(bowman.decay_aoe1x4_slx, SLX_DEBUG, bowman.decay_aoe2x2_output_slx,
                          bowman.decay_aoe1x4_images_path, IMAGES_DEBUG, bowman.decay_aoe2x2_output_image_path)

def process_bowman_walk():
    expand_images_and_slx(bowman.walk_aoe1x4_slx, SLX_DEBUG, bowman.walk_aoe2x2_output_slx,
                          bowman.walk_aoe1x4_images_path, IMAGES_DEBUG, bowman.walk_aoe2x2_output_image_path)



def process_improved_idle():
    expand_images_and_slx(improved.idle_aoe1x4_slx, None, improved.idle_aoe2x2_output_slx,
                          improved.idle_aoe1x4_images_path, None, improved.idle_aoe2x2_output_image_path)

def process_improved_attack():
    expand_images_and_slx(improved.attack_aoe1x4_slx, SLX_DEBUG, improved.attack_aoe2x2_output_slx,
                          improved.attack_aoe1x4_images_path, IMAGES_DEBUG, improved.attack_aoe2x2_output_image_path)

def process_improved_death():
    expand_images_and_slx(improved.death_aoe1x4_slx, SLX_DEBUG, improved.death_aoe2x2_output_slx,
                          improved.death_aoe1x4_images_path, IMAGES_DEBUG, improved.death_aoe2x2_output_image_path)

def process_improved_decay():
    expand_images_and_slx(improved.decay_aoe1x4_slx, SLX_DEBUG, improved.decay_aoe2x2_output_slx,
                          improved.decay_aoe1x4_images_path, IMAGES_DEBUG, improved.decay_aoe2x2_output_image_path)

def process_improved_walk():
    expand_images_and_slx(improved.walk_aoe1x4_slx, SLX_DEBUG, improved.walk_aoe2x2_output_slx,
                          improved.walk_aoe1x4_images_path, IMAGES_DEBUG, improved.walk_aoe2x2_output_image_path)

#
# def process_phalanx_walk2():
#     expand_images_and_slx(phalanx.death_aoe1x4_slx, SLX_DEBUG, phalanx.death_aoe2x2_output_slx,
#                           phalanx.death_aoe1x4_images_path, IMAGES_DEBUG, phalanx.death_aoe2x2_output_image_path)


def process_bush():
    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_33_x2/",
                               output_slx_file="bush_out/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_33_x2/")

    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_bush_66_x2/n_forage_bush_66_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_66_x2/",
                               output_slx_file="bush_out/n_forage_bush_66_x2/n_forage_bush_66_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_66_x2/")

    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_bush_x2/n_forage_bush_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_x2/",
                               output_slx_file="bush_out/n_forage_bush_x2/n_forage_bush_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_x2/")

    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_fruit_33_x2/n_forage_fruit_33_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_33_x2/",
                               output_slx_file="bush_out/n_forage_fruit_33_x2/n_forage_fruit_33_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_33_x2/")


    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_fruit_66_x2/n_forage_fruit_66_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_66_x2/",
                               output_slx_file="bush_out/n_forage_fruit_66_x2/n_forage_fruit_66_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_66_x2/")


    expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_fruit_x2/n_forage_fruit_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_x2/",
                               output_slx_file="bush_out/n_forage_fruit_x2/n_forage_fruit_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_x2/")
def process_palm():
    expand_images_and_slx_bush(input_slx_file="bush_in/n_tree_palm_x2/n_tree_palm_x2.slx",
                               input_image_dir="bush_in/n_tree_palm_x2/",
                               output_slx_file="bush_out/n_tree_palm_x2/n_tree_palm_x2.slx",
                               output_image_dir="bush_out/n_tree_palm_x2/")

def process_bush_scale():
    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_33_x2/",
                               output_slx_file="bush_out/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_33_x2/")

    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_bush_66_x2/n_forage_bush_66_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_66_x2/",
                               output_slx_file="bush_out/n_forage_bush_66_x2/n_forage_bush_66_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_66_x2/")

    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_bush_x2/n_forage_bush_x2.slx",
                               input_image_dir="bush_in/n_forage_bush_x2/",
                               output_slx_file="bush_out/n_forage_bush_x2/n_forage_bush_x2.slx",
                               output_image_dir="bush_out/n_forage_bush_x2/")

    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_fruit_33_x2/n_forage_fruit_33_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_33_x2/",
                               output_slx_file="bush_out/n_forage_fruit_33_x2/n_forage_fruit_33_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_33_x2/")


    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_fruit_66_x2/n_forage_fruit_66_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_66_x2/",
                               output_slx_file="bush_out/n_forage_fruit_66_x2/n_forage_fruit_66_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_66_x2/")


    expand_images_and_slx_bush_scale(input_slx_file="bush_in/n_forage_fruit_x2/n_forage_fruit_x2.slx",
                               input_image_dir="bush_in/n_forage_fruit_x2/",
                               output_slx_file="bush_out/n_forage_fruit_x2/n_forage_fruit_x2.slx",
                               output_image_dir="bush_out/n_forage_fruit_x2/")


def process_mandala():
    print("idle")
    expand_images_and_slx_mandala(input_slx_file="mandala_in/u_sie_mangonel_idleA_x2/u_sie_mangonel_idleA_x2.slx",
                               input_image_dir="mandala_in/u_sie_mangonel_idleA_x2/",
                               output_slx_file="mandala_out/u_sie_mangonel_idleA_x2/u_sie_mangonel_idleA_x2.slx",
                               output_image_dir="mandala_out/u_sie_mangonel_idleA_x2/")
    # print("walk")
    # expand_images_and_slx_mandala(input_slx_file="mandala_in/u_sie_mangonel_walkA_x2/u_sie_mangonel_walkA_x2.slx",
    #                            input_image_dir="mandala_in/u_sie_mangonel_walkA_x2/",
    #                            output_slx_file="mandala_out/u_sie_mangonel_walkA_x2/u_sie_mangonel_walkA_x2.slx",
    #                            output_image_dir="mandala_out/u_sie_mangonel_walkA_x2/")
    #
    # print("attack")
    # expand_images_and_slx_mandala(input_slx_file="mandala_in/u_sie_mangonel_attackA_x2/u_sie_mangonel_attackA_x2.slx",
    #                            input_image_dir="mandala_in/u_sie_mangonel_attackA_x2/",
    #                            output_slx_file="mandala_out/u_sie_mangonel_attackA_x2/u_sie_mangonel_attackA_x2.slx",
    #                            output_image_dir="mandala_out/u_sie_mangonel_attackA_x2/")

    # expand_images_and_slx_mandala(input_slx_file="mandala_in/u_sie_mangonel_walkA_x1/u_sie_mangonel_walkA_x1.slx",
    #                            input_image_dir="mandala_in/u_sie_mangonel_walkA_x1/",
    #                            output_slx_file="mandala_out/u_sie_mangonel_walkA_x1/u_sie_mangonel_walkA_x1.slx",
    #                            output_image_dir="mandala_out/u_sie_mangonel_walkA_x1/")
    #
    # expand_images_and_slx_mandala(input_slx_file="mandala_out/u_sie_mangonel_walkA_x1_helpers/u_sie_mangonel_walkA_x1.slx",
    #                            input_image_dir="mandala_out/u_sie_mangonel_walkA_x1_helpers/",
    #                            output_slx_file="mandala_out/u_sie_mangonel_walkA_x1/u_sie_mangonel_walkA_x1.slx",
    #                            output_image_dir="mandala_out/u_sie_mangonel_walkA_x1/")
    # expand_images_and_slx_mandala(input_slx_file="mandala_out/u_sie_mangonel_idleA_x2_helpers/u_sie_mangonel_idleA_x2.slx",
    #                            input_image_dir="mandala_out/u_sie_mangonel_idleA_x2_helpers/",
    #                            output_slx_file="mandala_out/u_sie_mangonel_idleA_x2/u_sie_mangonel_idleA_x2.slx",
    #                            output_image_dir="mandala_out/u_sie_mangonel_idleA_x2/")

def process_mandala_onager():
    print("onager")
    print("idle")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_onager_idleA_x2/u_sie_onager_idleA_x2.slx",
                               input_image_dir="mandala_in/u_sie_onager_idleA_x2/",
                               output_slx_file="mandala_out/u_sie_onager_idleA_x2/u_sie_onager_idleA_x2.slx",
                               output_image_dir="mandala_out/u_sie_onager_idleA_x2/")
    print("walk")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_onager_walkA_x2/u_sie_onager_walkA_x2.slx",
                               input_image_dir="mandala_in/u_sie_onager_walkA_x2/",
                               output_slx_file="mandala_out/u_sie_onager_walkA_x2/u_sie_onager_walkA_x2.slx",
                               output_image_dir="mandala_out/u_sie_onager_walkA_x2/")
    #
    print("attack")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_onager_attackA_x2/u_sie_onager_attackA_x2.slx",
                               input_image_dir="mandala_in/u_sie_onager_attackA_x2/",
                               output_slx_file="mandala_out/u_sie_onager_attackA_x2/u_sie_onager_attackA_x2.slx",
                               output_image_dir="mandala_out/u_sie_onager_attackA_x2/")

    print("idle sie")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_siege_onager_idleA_x2/u_sie_siege_onager_idleA_x2.slx",
                               input_image_dir="mandala_in/u_sie_siege_onager_idleA_x2/",
                               output_slx_file="mandala_out/u_sie_siege_onager_idleA_x2/u_sie_siege_onager_idleA_x2.slx",
                               output_image_dir="mandala_out/u_sie_siege_onager_idleA_x2/")
    print("walk sie")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_siege_onager_walkA_x2/u_sie_siege_onager_walkA_x2.slx",
                               input_image_dir="mandala_in/u_sie_siege_onager_walkA_x2/",
                               output_slx_file="mandala_out/u_sie_siege_onager_walkA_x2/u_sie_siege_onager_walkA_x2.slx",
                               output_image_dir="mandala_out/u_sie_siege_onager_walkA_x2/")
    #
    print("attack sie")
    expand_images_and_slx_mandala_onager(input_slx_file="mandala_in/u_sie_siege_onager_attackA_x2/u_sie_siege_onager_attackA_x2.slx",
                               input_image_dir="mandala_in/u_sie_siege_onager_attackA_x2/",
                               output_slx_file="mandala_out/u_sie_siege_onager_attackA_x2/u_sie_siege_onager_attackA_x2.slx",
                               output_image_dir="mandala_out/u_sie_siege_onager_attackA_x2/")


def process_mandala_mameluke():
    print("mame")

    print("attack")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame/u_cam_mameluke_attackA_x2/u_cam_mameluke_attackA_x2.slx",
                               input_image_dir="mandala_in/mame/u_cam_mameluke_attackA_x2/",
                               output_slx_file="mandala_out/mame/u_cam_mameluke_attackA_x2/u_cam_mameluke_attackA_x2.slx",
                               output_image_dir="mandala_out/mame/u_cam_mameluke_attackA_x2/")


    print("idle")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame/u_cam_mameluke_idleA_x2/u_cam_mameluke_idleA_x2.slx",
                               input_image_dir="mandala_in/mame/u_cam_mameluke_idleA_x2/",
                               output_slx_file="mandala_out/mame/u_cam_mameluke_idleA_x2/u_cam_mameluke_idleA_x2.slx",
                               output_image_dir="mandala_out/mame/u_cam_mameluke_idleA_x2/")


    print("walk")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame/u_cam_mameluke_walkA_x2/u_cam_mameluke_walkA_x2.slx",
                               input_image_dir="mandala_in/mame/u_cam_mameluke_walkA_x2/",
                               output_slx_file="mandala_out/mame/u_cam_mameluke_walkA_x2/u_cam_mameluke_walkA_x2.slx",
                               output_image_dir="mandala_out/mame/u_cam_mameluke_walkA_x2/")

def process_mandala_mameluke_elite():
    print("mame")
    print("attack")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_attackA_x2/u_cam_mameluke_elite_attackA_x2.slx",
                               input_image_dir="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_attackA_x2/",
                               output_slx_file="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_attackA_x2/u_cam_mameluke_elite_attackA_x2.slx",
                               output_image_dir="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_attackA_x2/")

    print("idle")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_idleA_x2/u_cam_mameluke_elite_idleA_x2.slx",
                               input_image_dir="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_idleA_x2/",
                               output_slx_file="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_idleA_x2/u_cam_mameluke_elite_idleA_x2.slx",
                               output_image_dir="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_idleA_x2/")

    print("walk")
    expand_images_and_slx_mandala_mame(input_slx_file="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_walkA_x2/u_cam_mameluke_elite_walkA_x2.slx",
                               input_image_dir="mandala_in/mame_shah_range_in/u_cam_mameluke_elite_walkA_x2/",
                               output_slx_file="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_walkA_x2/u_cam_mameluke_elite_walkA_x2.slx",
                               output_image_dir="mandala_out/mame_shah_range_in/u_cam_mameluke_elite_walkA_x2/")


def process_mandala_mameluke_elite_sld():
    print("mame")
    print("idle")

    expand_images_and_slx_mandala_mame_sld(
        input_dir=r"sld\shah_output\u_cav_hero_ismail_attackA_x2",
        output_dir=f"mandala_out/mame_sld/u_cav_hero_ismail_attackA_x2"
    )

    expand_images_and_slx_mandala_mame_sld(
        input_dir=r"sld\shah_output\u_cav_hero_ismail_idleA_x2",
        output_dir=f"mandala_out/mame_sld/u_cav_hero_ismail_idleA_x2"
    )

    expand_images_and_slx_mandala_mame_sld(
        input_dir=r"sld\shah_output\u_cav_hero_ismail_walkA_x2",
        output_dir=f"mandala_out/mame_sld/u_cav_hero_ismail_walkA_x2"
    )

def process_mandala_chicken_herd_sld():
    print("chicken herd")
    print("idle")


    color="black"
    color="brown"
    color="white"
    expand_images_and_slx_mandala_chicken_herd_sld(
        input_dir=fr"sld\chicken_herd\a_herd_chicken_{color}_idleA_x2",
        output_dir=f"mandala_out/chicken_herd_sld/a_herd_chicken_{color}_idleA_x2"
    )

    expand_images_and_slx_mandala_chicken_herd_sld(
        input_dir=fr"sld\chicken_herd\a_herd_chicken_{color}_idleB_x2",
        output_dir=f"mandala_out/chicken_herd_sld/a_herd_chicken_{color}_idleB_x2"
    )

    expand_images_and_slx_mandala_chicken_herd_sld(
        input_dir=rf"sld\chicken_herd\a_herd_chicken_{color}_walkA_x2",
        output_dir=f"mandala_out/chicken_herd_sld/a_herd_chicken_{color}_walkA_x2"
    )




def process_photon():
    expand_images_and_slx_photon(input_image_dir=f"photon_in/portrait/",
                               output_image_dir=f"photon_out/portrait", dds=True)

    # s="idleA"
    # expand_images_and_slx_photon(input_image_dir=f"photon_in/u_arc_photonman_{s}_x2/",
    #                            output_image_dir=f"photon_out/u_arc_photonman_{s}_x2")
    #
    s="attackA"
    expand_images_and_slx_photon(input_image_dir=f"photon_in/u_arc_photonman_{s}_x2/",
                               output_image_dir=f"photon_out/u_arc_photonman_{s}_x2")


    s="deathA"
    expand_images_and_slx_photon(input_image_dir=f"photon_in/u_arc_photonman_{s}_x2/",
                               output_image_dir=f"photon_out/u_arc_photonman_{s}_x2")


    s="decayA"
    expand_images_and_slx_photon(input_image_dir=f"photon_in/u_arc_photonman_{s}_x2/",
                               output_image_dir=f"photon_out/u_arc_photonman_{s}_x2")


    s="walkA"
    expand_images_and_slx_photon(input_image_dir=f"photon_in/u_arc_photonman_{s}_x2/",
                               output_image_dir=f"photon_out/u_arc_photonman_{s}_x2")

    # expand_images_and_slx_bush(input_slx_file="bush_in/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
    #                            input_image_dir="bush_in/n_forage_bush_33_x2/",
    #                            output_slx_file="bush_out/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
    #                            output_image_dir="bush_out/n_forage_bush_33_x2/")

# example of scaling
# def process_bush_scale():
#     expand_images_and_slx("bush_in/n_forage_bush_33_x2/n_forage_bush_33_x2.slx", SLX_DEBUG, "bush_out_scaled/n_forage_bush_33_x2/n_forage_bush_33_x2.slx",
#                           "bush_in/n_forage_bush_33_x2/", IMAGES_DEBUG,"bush_out_scaled/n_forage_bush_33_x2/")

def process_priest():

    icon = "folded-hands.256x256.png"
    icon = "folded-hands.256x247.png"
    icon = "folded-hands.256x247_blue.png"
    #icon = "person-with-folded-hands.256x256.png"
    expand_images_and_slx_boar(input_slx_file="priest_in/u_monk_west_idleA_x2/u_monk_west_idleA_x2.slx",
                               input_image_dir="priest_in/u_monk_west_idleA_x2/",
                               output_slx_file="priest_out/u_monk_west_idleA_x2/u_monk_west_idleA_x2.slx",
                               output_image_dir="priest_out/u_monk_west_idleA_x2/",
                               icon_path=icon, icon_scale=0.25)

    expand_images_and_slx_boar(input_slx_file="priest_in/u_monk_west_attackA_x2/u_monk_west_attackA_x2.slx",
                               input_image_dir="priest_in/u_monk_west_attackA_x2/",
                               output_slx_file="priest_out/u_monk_west_attackA_x2/u_monk_west_attackA_x2.slx",
                               output_image_dir="priest_out/u_monk_west_attackA_x2/",
                               icon_path=icon, icon_scale=0.25)

    expand_images_and_slx_boar(input_slx_file="priest_in/u_monk_west_walkA_x2/u_monk_west_walkA_x2.slx",
                               input_image_dir="priest_in/u_monk_west_walkA_x2/",
                               output_slx_file="priest_out/u_monk_west_walkA_x2/u_monk_west_walkA_x2.slx",
                               output_image_dir="priest_out/u_monk_west_walkA_x2/",
                               icon_path=icon, icon_scale=0.25)

def process_priest_aztec():

    icon = "folded-hands.256x256.png"
    icon = "folded-hands.256x247.png"
    icon = "folded-hands.256x247_blue.png"
    #icon = "person-with-folded-hands.256x256.png"
    expand_images_and_slx_boar(input_slx_file="priest_in/aztec/u_monk_meso_idleA_x2/u_monk_meso_idleA_x2.slx",
                               input_image_dir="priest_in/aztec/u_monk_meso_idleA_x2/",
                               output_slx_file="priest_out/aztec/u_monk_meso_idleA_x2/u_monk_meso_idleA_x2.slx",
                               output_image_dir="priest_out/aztec/u_monk_meso_idleA_x2/",
                               icon_path=icon, icon_scale=0.25)
    expand_images_and_slx_boar(input_slx_file="priest_in/aztec/u_monk_meso_attackA_x2/u_monk_meso_attackA_x2.slx",
                               input_image_dir="priest_in/aztec/u_monk_meso_attackA_x2/",
                               output_slx_file="priest_out/aztec/u_monk_meso_attackA_x2/u_monk_meso_attackA_x2.slx",
                               output_image_dir="priest_out/aztec/u_monk_meso_attackA_x2/",
                               icon_path=icon, icon_scale=0.25)
    expand_images_and_slx_boar(input_slx_file="priest_in/aztec/u_monk_meso_walkA_x2/u_monk_meso_walkA_x2.slx",
                               input_image_dir="priest_in/aztec/u_monk_meso_walkA_x2/",
                               output_slx_file="priest_out/aztec/u_monk_meso_walkA_x2/u_monk_meso_walkA_x2.slx",
                               output_image_dir="priest_out/aztec/u_monk_meso_walkA_x2/",
                               icon_path=icon, icon_scale=0.25)
def process_priest_carry():


    #icon = "Meaning-Sun-Emoji-resize.bmp"
    icon = "Meaning-Sun-Emoji.png"
    icon = "sun.png"
    icon = "sun21.png"
    icon = "sun22.png"
    icon = "sun_mozilla6.png" #chosen from this icon, with borders
    icon = "0001_no_alpha.png"
    icon = "sun_mozilla8.png"
    icon = "sun_mozilla9.png" #almost yellow all
    icon = "sun_mozilla10-bright-yellow.png"
    # icon = "sun_mozilla11.png" # chyba ciut za ciemny
    # icon = "0001_no_alpha4.png"
    # icon = "0001_no_alpha5-dark-yellow.png"

    scale = 0.08
    height = 250
    # scale = 1
    # height = 365
    expand_images_and_slx_boar(input_slx_file="priest_in/aztec/u_monk_meso_carryidleA_x2/u_monk_meso_carryidleA_x2.slx",
                               input_image_dir="priest_in/aztec/u_monk_meso_carryidleA_x2/",
                               output_slx_file="priest_out/aztec/u_monk_meso_carryidleA_x2/u_monk_meso_carryidleA_x2.slx",
                               output_image_dir="priest_out/aztec/u_monk_meso_carryidleA_x2/",
                               icon_path=icon, icon_scale=scale, icon_height=height)

    expand_images_and_slx_boar(input_slx_file="priest_in/aztec/u_monk_meso_carrywalkA_x2/u_monk_meso_carrywalkA_x2.slx",
                               input_image_dir="priest_in/aztec/u_monk_meso_carrywalkA_x2/",
                               output_slx_file="priest_out/aztec/u_monk_meso_carrywalkA_x2/u_monk_meso_carrywalkA_x2.slx",
                               output_image_dir="priest_out/aztec/u_monk_meso_carrywalkA_x2/",
                               icon_path=icon, icon_scale=scale, icon_height=height)

    expand_images_and_slx_boar(input_slx_file="priest_in/carry/u_monk_west_carryidleA_x2/u_monk_west_carryidleA_x2.slx",
                               input_image_dir="priest_in/carry/u_monk_west_carryidleA_x2/",
                               output_slx_file="priest_out/carry/u_monk_west_carryidleA_x2/u_monk_west_carryidleA_x2.slx",
                               output_image_dir="priest_out/carry/u_monk_west_carryidleA_x2/",
                               icon_path=icon, icon_scale=scale, icon_height=height)

    expand_images_and_slx_boar(input_slx_file="priest_in/carry/u_monk_west_carrywalkA_x2/u_monk_west_carrywalkA_x2.slx",
                               input_image_dir="priest_in/carry/u_monk_west_carrywalkA_x2/",
                               output_slx_file="priest_out/carry/u_monk_west_carrywalkA_x2/u_monk_west_carrywalkA_x2.slx",
                               output_image_dir="priest_out/carry/u_monk_west_carrywalkA_x2/",
                               icon_path=icon, icon_scale=scale, icon_height=height)


def process_priest_region(name="afri"):


    icon = "folded-hands.256x247_blue.png"
    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_idleA_x2/u_monk_{name}_idleA_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_idleA_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_idleA_x2/u_monk_{name}_idleA_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_idleA_x2/",
    #                            icon_path=icon, icon_scale=0.25)
    #
    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_idleB_x2/u_monk_{name}_idleB_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_idleB_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_idleB_x2/u_monk_{name}_idleB_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_idleB_x2/",
    #                            icon_path=icon, icon_scale=0.25)
    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_attackA_x2/u_monk_{name}_attackA_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_attackA_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_attackA_x2/u_monk_{name}_attackA_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_attackA_x2/",
    #                            icon_path=icon, icon_scale=0.25)

    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_attackB_x2/u_monk_{name}_attackB_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_attackB_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_attackB_x2/u_monk_{name}_attackB_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_attackB_x2/",
    #                            icon_path=icon, icon_scale=0.25)
    #
    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_walkA_x2/u_monk_{name}_walkA_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_walkA_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_walkA_x2/u_monk_{name}_walkA_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_walkA_x2/",
    #                            icon_path=icon, icon_scale=0.25)
    #
    #icon = "sun_mozilla10-bright-yellow.png"
    # icon = "sun_mozilla11-brown-yellow.png"
    # icon = "sun_mozilla14.png"
    # scale = 0.08
    # height = 250

    scale = 1
    height = 250
    icon = "0001_alpha_cropped2.png"
    icon = "0001_no_alpha3_cropped_borderize_alpha255.png"

    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_carryidleA_x2/u_monk_{name}_carryidleA_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_carryidleA_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_carryidleA_x2/u_monk_{name}_carryidleA_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_carryidleA_x2/",
    #                            icon_path=icon, icon_scale=scale, icon_height=height)

    expand_images_and_slx_boar_sld(input_dir=f"priest_in/new/{name}/carryidle-out/",
                               output_dir=f"priest_in/new/{name}/carryidle-out-sld/",
                               icon_path=icon, icon_scale=scale, icon_height=height)


    # expand_images_and_slx_boar(input_slx_file=f"priest_in/new/{name}/u_monk_{name}_carrywalkA_x2/u_monk_{name}_carrywalkA_x2.slx",
    #                            input_image_dir=f"priest_in/new/{name}/u_monk_{name}_carrywalkA_x2/",
    #                            output_slx_file=f"priest_out/new/{name}/u_monk_{name}_carrywalkA_x2/u_monk_{name}_carrywalkA_x2.slx",
    #                            output_image_dir=f"priest_out/new/{name}/u_monk_{name}_carrywalkA_x2/",
    #                            icon_path=icon, icon_scale=scale, icon_height=height)

def process_priest_region_sld(name="afri"):


    input_dir_root = "priest_in/sld/"
    output_dir_root = "priest_out/sld/"

    monk_list = os.listdir(input_dir_root)
    monk_list = ["meso"]

    folded_hands_regex = [
        # "_idle",
        # "_attack",
        "_walk",
    ]

    sun_icon = [
        "_carryidle",
        "_carrywalk",
    ]

    regex_folded = re.compile('|'.join(re.escape(sub) for sub in folded_hands_regex))
    regex_sun = re.compile('|'.join(re.escape(sub) for sub in sun_icon))


    for name in monk_list:
        monk_path = os.path.join(input_dir_root, name)
        input_dir_files = os.listdir(monk_path)

        match_folded = [s for s in input_dir_files if regex_folded.search(s)]
        match_sun = [s for s in input_dir_files if regex_sun.search(s)]

        for action in match_folded:

            icon = "folded-hands.256x247_blue2.png"
            #icon = "folded-hands.256x248_blue3.png"
            scale = 0.25

            input_dir = os.path.join(monk_path, action)
            output_dir = os.path.join(output_dir_root, name, action )
            expand_images_and_slx_boar_sld(input_dir=input_dir,
                                       output_dir=output_dir,
                                       icon_path=icon, icon_scale=scale)

        # for action in match_sun:
        #     scale = 1
        #     height = 250
        #     icon = "0001_no_alpha3_cropped_borderize_alpha255.png"
        #
        #     input_dir = os.path.join(monk_path, action)
        #     output_dir = os.path.join(output_dir_root, name, action )
        #     expand_images_and_slx_boar_sld(input_dir=input_dir,
        #                                output_dir=output_dir,
        #                                icon_path=icon, icon_scale=scale, icon_height=height)



def process_priest_carry_animated():
    # icon = "Meaning-Sun-Emoji-resize.bmp"
    icon = "Meaning-Sun-Emoji.png"
    icon = "sun.png"
    icon = "sun21.png"
    icon = "sun22.png"
    icon = "priest_out/carry/relic_merge_v2"
    # icon = "person-with-folded-hands.256x256.png"
    scale = 1
    height = 400
    # expand_images_and_slx_boar_multi(input_slx_file="priest_in/carry/u_monk_west_carryidleA_x2/u_monk_west_carryidleA_x2.slx",
    #                            input_image_dir="priest_in/carry/u_monk_west_carryidleA_x2/",
    #                            output_slx_file="priest_out/carry/u_monk_west_carryidleA_x2/u_monk_west_carryidleA_x2.slx",
    #                            output_image_dir="priest_out/carry/u_monk_west_carryidleA_x2/",
    #                            icon_path=icon, icon_scale=scale, icon_height=height)
    expand_images_and_slx_boar_multi(input_slx_file="priest_in/carry/u_monk_west_carrywalkA_x2/u_monk_west_carrywalkA_x2.slx",
                               input_image_dir="priest_in/carry/u_monk_west_carrywalkA_x2/",
                               output_slx_file="priest_out/carry/u_monk_west_carrywalkA_x2/u_monk_west_carrywalkA_x2.slx",
                               output_image_dir="priest_out/carry/u_monk_west_carrywalkA_x2/",
                               icon_path=icon, icon_scale=scale, icon_height=height)



def process_priest_range():

    print("idle")
    expand_images_and_slx_mandala_priest(input_slx_file="priest_out/u_monk_west_idleA_x2/u_monk_west_idleA_x2.slx",
                               input_image_dir="priest_out/u_monk_west_idleA_x2/",
                               output_slx_file="priest_out/range/u_monk_west_idleA_x2/u_monk_west_idleA_x2.slx",
                               output_image_dir="priest_out/range/u_monk_west_idleA_x2/")
    # print("attack")
    # expand_images_and_slx_mandala_priest(input_slx_file="priest_out/u_monk_west_attackA_x2/u_monk_west_attackA_x2.slx",
    #                            input_image_dir="priest_out/u_monk_west_attackA_x2/",
    #                            output_slx_file="priest_out/range/u_monk_west_attackA_x2/u_monk_west_attackA_x2.slx",
    #                            output_image_dir="priest_out/range/u_monk_west_attackA_x2/")
    # print("walk")
    # expand_images_and_slx_mandala_priest(input_slx_file="priest_out/u_monk_west_walkA_x2/u_monk_west_walkA_x2.slx",
    #                            input_image_dir="priest_out/u_monk_west_walkA_x2/",
    #                            output_slx_file="priest_out/range/u_monk_west_walkA_x2/u_monk_west_walkA_x2.slx",
    #                            output_image_dir="priest_out/range/u_monk_west_walkA_x2/")

def process_priest_treb():

    print("treb constr")
    prefix = "g:/aoe2_wip/aoe-mods/models_treb/"
    expand_images_and_slx_mandala_treb(input_slx_file=prefix + "treb_in/u_sie_construction_trebuchet_x2/u_sie_construction_trebuchet_x2.slx",
                               input_image_dir=prefix + "treb_in/u_sie_construction_trebuchet_x2/",
                               output_slx_file=prefix + "treb_out/u_sie_construction_trebuchet_x2/u_sie_construction_trebuchet_x2.slx",
                               output_image_dir=prefix + "treb_out/u_sie_construction_trebuchet_x2/")

    expand_images_and_slx_mandala_treb(input_slx_file=prefix + "treb_in/u_sie_packed_trebuchet_idleA_x2/u_sie_packed_trebuchet_idleA_x2.slx",
                               input_image_dir=prefix + "treb_in/u_sie_packed_trebuchet_idleA_x2/",
                               output_slx_file=prefix + "treb_out/u_sie_packed_trebuchet_idleA_x2/u_sie_packed_trebuchet_idleA_x2.slx",
                               output_image_dir=prefix + "treb_out/u_sie_packed_trebuchet_idleA_x2/")

    expand_images_and_slx_mandala_treb(input_slx_file=prefix + "treb_in/u_sie_packed_trebuchet_walkA_x2/u_sie_packed_trebuchet_walkA_x2.slx",
                               input_image_dir=prefix + "treb_in/u_sie_packed_trebuchet_walkA_x2/",
                               output_slx_file=prefix + "treb_out/u_sie_packed_trebuchet_walkA_x2/u_sie_packed_trebuchet_walkA_x2.slx",
                               output_image_dir=prefix + "treb_out/u_sie_packed_trebuchet_walkA_x2/")

    expand_images_and_slx_mandala_treb(input_slx_file=prefix + "treb_in/u_sie_unpacked_trebuchet_attackA_x2/u_sie_unpacked_trebuchet_attackA_x2.slx",
                               input_image_dir=prefix + "treb_in/u_sie_unpacked_trebuchet_attackA_x2/",
                               output_slx_file=prefix + "treb_out/u_sie_unpacked_trebuchet_attackA_x2/u_sie_unpacked_trebuchet_attackA_x2.slx",
                               output_image_dir=prefix + "treb_out/u_sie_unpacked_trebuchet_attackA_x2/")

    expand_images_and_slx_mandala_treb(input_slx_file=prefix + "treb_in/u_sie_unpacked_trebuchet_idleA_x2/u_sie_unpacked_trebuchet_idleA_x2.slx",
                               input_image_dir=prefix + "treb_in/u_sie_unpacked_trebuchet_idleA_x2/",
                               output_slx_file=prefix + "treb_out/u_sie_unpacked_trebuchet_idleA_x2/u_sie_unpacked_trebuchet_idleA_x2.slx",
                               output_image_dir=prefix + "treb_out/u_sie_unpacked_trebuchet_idleA_x2/")

def process_boar():

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_boar_idleA_x2/a_hunt_boar_idleA_x2.slx",
                               input_image_dir="boar_in/a_hunt_boar_idleA_x2/",
                               output_slx_file="boar_out/a_hunt_boar_idleA_x2/a_hunt_boar_idleA_x2.slx",
                               output_image_dir="boar_out/a_hunt_boar_idleA_x2/")

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_boar_attackA_x2/a_hunt_boar_attackA_x2.slx",
                               input_image_dir="boar_in/a_hunt_boar_attackA_x2/",
                               output_slx_file="boar_out/a_hunt_boar_attackA_x2/a_hunt_boar_attackA_x2.slx",
                               output_image_dir="boar_out/a_hunt_boar_attackA_x2/")

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_boar_idleB_x2/a_hunt_boar_idleB_x2.slx",
                               input_image_dir="boar_in/a_hunt_boar_idleB_x2/",
                               output_slx_file="boar_out/a_hunt_boar_idleB_x2/a_hunt_boar_idleB_x2.slx",
                               output_image_dir="boar_out/a_hunt_boar_idleB_x2/")

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_boar_runA_x2/a_hunt_boar_runA_x2.slx",
                               input_image_dir="boar_in/a_hunt_boar_runA_x2/",
                               output_slx_file="boar_out/a_hunt_boar_runA_x2/a_hunt_boar_runA_x2.slx",
                               output_image_dir="boar_out/a_hunt_boar_runA_x2/")

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_boar_walkA_x2/a_hunt_boar_walkA_x2.slx",
                               input_image_dir="boar_in/a_hunt_boar_walkA_x2/",
                               output_slx_file="boar_out/a_hunt_boar_walkA_x2/a_hunt_boar_walkA_x2.slx",
                               output_image_dir="boar_out/a_hunt_boar_walkA_x2/")

def process_rhino():
    icon_path="rhinoceros.256x168_contour1.png"
    icon_scale=0.45
    icon_height=182
    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_rhino_idleA_x2/a_hunt_rhino_idleA_x2.slx",
                               input_image_dir="boar_in/a_hunt_rhino_idleA_x2/",
                               output_slx_file="boar_out/a_hunt_rhino_idleA_x2/a_hunt_rhino_idleA_x2.slx",
                               output_image_dir="boar_out/a_hunt_rhino_idleA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_rhino_walkA_x2/a_hunt_rhino_walkA_x2.slx",
                               input_image_dir="boar_in/a_hunt_rhino_walkA_x2/",
                               output_slx_file="boar_out/a_hunt_rhino_walkA_x2/a_hunt_rhino_walkA_x2.slx",
                               output_image_dir="boar_out/a_hunt_rhino_walkA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_rhino_attackA_x2/a_hunt_rhino_attackA_x2.slx",
                               input_image_dir="boar_in/a_hunt_rhino_attackA_x2/",
                               output_slx_file="boar_out/a_hunt_rhino_attackA_x2/a_hunt_rhino_attackA_x2.slx",
                               output_image_dir="boar_out/a_hunt_rhino_attackA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_rhino_runA_x2/a_hunt_rhino_runA_x2.slx",
                               input_image_dir="boar_in/a_hunt_rhino_runA_x2/",
                               output_slx_file="boar_out/a_hunt_rhino_runA_x2/a_hunt_rhino_runA_x2.slx",
                               output_image_dir="boar_out/a_hunt_rhino_runA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)



def process_elephant():
    icon_path="elephant.256x222.png"
    icon_path="elephant.256x178_contour1.png"
    icon_scale=0.45
    icon_height=182
    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_elephant_idleA_x2/a_hunt_elephant_idleA_x2.slx",
                               input_image_dir="boar_in/a_hunt_elephant_idleA_x2/",
                               output_slx_file="boar_out/a_hunt_elephant_idleA_x2/a_hunt_elephant_idleA_x2.slx",
                               output_image_dir="boar_out/a_hunt_elephant_idleA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_elephant_walkA_x2/a_hunt_elephant_walkA_x2.slx",
                               input_image_dir="boar_in/a_hunt_elephant_walkA_x2/",
                               output_slx_file="boar_out/a_hunt_elephant_walkA_x2/a_hunt_elephant_walkA_x2.slx",
                               output_image_dir="boar_out/a_hunt_elephant_walkA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_elephant_attackA_x2/a_hunt_elephant_attackA_x2.slx",
                               input_image_dir="boar_in/a_hunt_elephant_attackA_x2/",
                               output_slx_file="boar_out/a_hunt_elephant_attackA_x2/a_hunt_elephant_attackA_x2.slx",
                               output_image_dir="boar_out/a_hunt_elephant_attackA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)

    expand_images_and_slx_boar(input_slx_file="boar_in/a_hunt_elephant_runA_x2/a_hunt_elephant_runA_x2.slx",
                               input_image_dir="boar_in/a_hunt_elephant_runA_x2/",
                               output_slx_file="boar_out/a_hunt_elephant_runA_x2/a_hunt_elephant_runA_x2.slx",
                               output_image_dir="boar_out/a_hunt_elephant_runA_x2/",
                               icon_path=icon_path, icon_scale=icon_scale, icon_height=icon_height)


def process_priest_farms_tc():

    # print("foundations tc")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/foundations/b_misc_foundation_town_center_x2/b_misc_foundation_town_center_x2.slx",
    #                            input_image_dir="mandala_in/foundations/b_misc_foundation_town_center_x2/",
    #                            output_slx_file="mandala_out/foundations/b_misc_foundation_town_center_x2/b_misc_foundation_town_center_x2.slx",
    #                            output_image_dir="mandala_out/foundations/b_misc_foundation_town_center_x2/")


    # print("tc dark")  # old version
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_dark_kob/b_dark_town_center_age1_main_x2/b_dark_town_center_age1_main_x2.slx",
    #                            input_image_dir="mandala_in/tc_dark_kob/b_dark_town_center_age1_main_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_dark_town_center_age1_main_x2/b_dark_town_center_age1_main_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_dark_town_center_age1_main_x2/")

    print("tc dark")
    expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_dark_kob2/b_dark_town_center_age1_main_x2/b_dark_town_center_age1_main_x2.slx",
                               input_image_dir="mandala_in/tc_dark_kob2/b_dark_town_center_age1_main_x2/",
                               output_slx_file="mandala_out/tc_orie2/b_dark_town_center_age1_main_x2/b_dark_town_center_age1_main_x2.slx",
                               output_image_dir="mandala_out/tc_orie2/b_dark_town_center_age1_main_x2/")

    # print("tc age2")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age2_shadow_x2/b_orie_town_center_age2_shadow_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age2_shadow_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age2_shadow_x2/b_orie_town_center_age2_shadow_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age2_shadow_x2/")
    #
    # print("tc age3")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age3_shadow_x2/b_orie_town_center_age3_shadow_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age3_shadow_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age3_shadow_x2/b_orie_town_center_age3_shadow_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age3_shadow_x2/")
    #
    # print("tc age4")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age4_shadow_x2/b_orie_town_center_age4_shadow_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age4_shadow_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age4_shadow_x2/b_orie_town_center_age4_shadow_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age4_shadow_x2/")

    # print("tc age2")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age2_x2/b_orie_town_center_age2_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age2_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age2_x2/b_orie_town_center_age2_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age2_x2/")
    #
    # print("tc age3")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age3_x2/b_orie_town_center_age3_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age3_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age3_x2/b_orie_town_center_age3_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age3_x2/")
    #
    # print("tc age4")
    # expand_images_and_slx_farms_tc(input_slx_file="mandala_in/tc_orie/b_orie_town_center_age4_x2/b_orie_town_center_age4_x2.slx",
    #                            input_image_dir="mandala_in/tc_orie/b_orie_town_center_age4_x2/",
    #                            output_slx_file="mandala_out/tc_orie/b_orie_town_center_age4_x2/b_orie_town_center_age4_x2.slx",
    #                            output_image_dir="mandala_out/tc_orie/b_orie_town_center_age4_x2/")
def process_priest_farms_mill():

    # print("foundations mill")
    # expand_images_and_slx_farms_mill(input_slx_file="mandala_in/foundations/b_misc_foundation_mill_x2/b_misc_foundation_mill_x2.slx",
    #                            input_image_dir="mandala_in/foundations/b_misc_foundation_mill_x2/",
    #                            output_slx_file="mandala_out/foundations/b_misc_foundation_mill_x2/b_misc_foundation_mill_x2.slx",
    #                            output_image_dir="mandala_out/foundations/b_misc_foundation_mill_x2/")


    print("mill orie dark")
    expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_dark_mill_age1_x2/b_dark_mill_age1_x2.slx",
                               input_image_dir="mandala_in/mill_orie/b_dark_mill_age1_x2/",
                               output_slx_file="mandala_out/mill_orie/b_dark_mill_age1_x2/b_dark_mill_age1_x2.slx",
                               output_image_dir="mandala_out/mill_orie/b_dark_mill_age1_x2/")

    print("mill orie age2")
    expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_orie_mill_age2_x2/b_orie_mill_age2_x2.slx",
                               input_image_dir="mandala_in/mill_orie/b_orie_mill_age2_x2/",
                               output_slx_file="mandala_out/mill_orie/b_orie_mill_age2_x2/b_orie_mill_age2_x2.slx",
                               output_image_dir="mandala_out/mill_orie/b_orie_mill_age2_x2/")

    print("mill orie age3")
    expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_orie_mill_age3_x2/b_orie_mill_age3_x2.slx",
                               input_image_dir="mandala_in/mill_orie/b_orie_mill_age3_x2/",
                               output_slx_file="mandala_out/mill_orie/b_orie_mill_age3_x2/b_orie_mill_age3_x2.slx",
                               output_image_dir="mandala_out/mill_orie/b_orie_mill_age3_x2/")


def process_other_tc_farms():
    print("tc farms")
    #style_list = ["afri", "asia", "ceas", "east", "indi", "medi", "meso", "seas", "slav", "west"]
    #style_list = ["east", "medi", "asia"]
    #style_list = ["afri", "ceas", "indi", "meso", "seas", "slav", "west"]
    style_list = ["afri", "asia", "ceas", "east", "indi", "medi", "meso", "seas", "slav", "west"]
    for style in style_list:
        print(style)
        for age in [2,3,4]:
            print(age)
            # expand_images_and_slx_farms_tc(input_slx_file=f"mandala_in/tc_other/b_{style}_town_center_age{age}_shadow_x2/b_{style}_town_center_age{age}_shadow_x2.slx",
            #                            input_image_dir=f"mandala_in/tc_other/b_{style}_town_center_age{age}_shadow_x2/",
            #                            output_slx_file=f"mandala_out/tc_other/b_{style}_town_center_age{age}_shadow_x2/b_{style}_town_center_age{age}_shadow_x2.slx",
            #                            output_image_dir=f"mandala_out/tc_other/b_{style}_town_center_age{age}_shadow_x2/")
            expand_images_and_slx_farms_tc(input_slx_file=f"mandala_in/tc_other2/b_{style}_town_center_age{age}_x2/b_{style}_town_center_age{age}_x2.slx",
                                       input_image_dir=f"mandala_in/tc_other2/b_{style}_town_center_age{age}_x2/",
                                       output_slx_file=f"mandala_out/tc_other2/b_{style}_town_center_age{age}_x2/b_{style}_town_center_age{age}_x2.slx",
                                       output_image_dir=f"mandala_out/tc_other2/b_{style}_town_center_age{age}_x2/")



def process_other_mill_farms():

    # print("foundations mill")
    # expand_images_and_slx_farms_mill(input_slx_file="mandala_in/foundations/b_misc_foundation_mill_x2/b_misc_foundation_mill_x2.slx",
    #                            input_image_dir="mandala_in/foundations/b_misc_foundation_mill_x2/",
    #                            output_slx_file="mandala_out/foundations/b_misc_foundation_mill_x2/b_misc_foundation_mill_x2.slx",
    #                            output_image_dir="mandala_out/foundations/b_misc_foundation_mill_x2/")

    # print("mill orie dark")
    # expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_dark_mill_age1_x2/b_dark_mill_age1_x2.slx",
    #                            input_image_dir="mandala_in/mill_orie/b_dark_mill_age1_x2/",
    #                            output_slx_file="mandala_out/mill_orie/b_dark_mill_age1_x2/b_dark_mill_age1_x2.slx",
    #                            output_image_dir="mandala_out/mill_orie/b_dark_mill_age1_x2/")

    # print("mill orie age2")
    # expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_orie_mill_age2_x2/b_orie_mill_age2_x2.slx",
    #                            input_image_dir="mandala_in/mill_orie/b_orie_mill_age2_x2/",
    #                            output_slx_file="mandala_out/mill_orie/b_orie_mill_age2_x2/b_orie_mill_age2_x2.slx",
    #                            output_image_dir="mandala_out/mill_orie/b_orie_mill_age2_x2/")

    # print("mill orie age3")
    # expand_images_and_slx_farms_mill(input_slx_file="mandala_in/mill_orie/b_orie_mill_age3_x2/b_orie_mill_age3_x2.slx",
    #                            input_image_dir="mandala_in/mill_orie/b_orie_mill_age3_x2/",
    #                            output_slx_file="mandala_out/mill_orie/b_orie_mill_age3_x2/b_orie_mill_age3_x2.slx",
    #                            output_image_dir="mandala_out/mill_orie/b_orie_mill_age3_x2/")

    print("mill farms")
    #style_list = ["afri", "asia", "ceas", "east", "indi", "medi", "meso", "seas", "slav", "west"]
    #style_list = ["afri", "asia", "ceas", "east"]
    #style_list = [                                 "indi", "medi", "meso", ]
    style_list = [                                                           "seas", "slav", "west"]



    for style in style_list:
        print(style)
        for age in [2,3]:
            # if style == "seas" and age == 2:
            #     continue
            print(age)
            expand_images_and_slx_farms_mill(input_slx_file=f"mandala_in/mill_other/b_{style}_mill_age{age}_x2/b_{style}_mill_age{age}_x2.slx",
                                       input_image_dir=f"mandala_in/mill_other/b_{style}_mill_age{age}_x2/",
                                       output_slx_file=f"mandala_out/mill_other/b_{style}_mill_age{age}_x2/b_{style}_mill_age{age}_x2.slx",
                                       output_image_dir=f"mandala_out/mill_other/b_{style}_mill_age{age}_x2/")


def process_other_mill_farms_folwark():
    # expand_images_and_slx_farms_folwark(input_slx_file="mandala_in/mill_folwark/b_dark_folwark_age1_x2/b_dark_folwark_age1_x2.slx",
    #                            input_image_dir="mandala_in/mill_folwark/b_dark_folwark_age1_x2/",
    #                            output_slx_file="mandala_out/mill_folwark/b_dark_folwark_age1_x2/b_dark_folwark_age1_x2.slx",
    #                            output_image_dir="mandala_out/mill_folwark/b_dark_folwark_age1_x2/")
    expand_images_and_slx_farms_folwark(input_slx_file="mandala_in/mill_folwark/b_slav_folwark_age2_x2/b_slav_folwark_age2_x2.slx",
                               input_image_dir="mandala_in/mill_folwark/b_slav_folwark_age2_x2/",
                               output_slx_file="mandala_out/mill_folwark/b_slav_folwark_age2_x2/b_slav_folwark_age2_x2.slx",
                               output_image_dir="mandala_out/mill_folwark/b_slav_folwark_age2_x2/")
    expand_images_and_slx_farms_folwark(input_slx_file="mandala_in/mill_folwark/b_slav_folwark_age3_x2/b_slav_folwark_age3_x2.slx",
                               input_image_dir="mandala_in/mill_folwark/b_slav_folwark_age3_x2/",
                               output_slx_file="mandala_out/mill_folwark/b_slav_folwark_age3_x2/b_slav_folwark_age2_x3.slx",
                               output_image_dir="mandala_out/mill_folwark/b_slav_folwark_age3_x2/")


def process_wall():
    WALL_DIR = "wall_in_x1"
    WALL_DIR_OUTPUT = "wall_out_x1"
    STYLE = "b_afri_wall_"
    TYPE = "fortified_x1"
    REFERENCE= "walls_pi/b_afri_wall_fortified_x1/"
    input_slx_file = f"{WALL_DIR}/{STYLE}{TYPE}/{STYLE}{TYPE}.slx"
    input_image_dir= f"{WALL_DIR}/{STYLE}{TYPE}/"

    output_slx_file = f"{WALL_DIR_OUTPUT}/{STYLE}{TYPE}/{STYLE}{TYPE}.slx"
    output_image_dir= f"{WALL_DIR_OUTPUT}/{STYLE}{TYPE}/"

    expand_images_and_slx_wall(input_slx_file=input_slx_file,
                               input_image_dir=input_image_dir,
                               output_slx_file=output_slx_file,
                               output_image_dir=output_image_dir,
                               reference=REFERENCE)

def process_wall_x2():
    WALL_DIR = "wall_in_x2"
    WALL_DIR_OUTPUT = "wall_out_x2"
    STYLE = "b_afri_wall_"
    TYPE = "fortified_x2"

    input_slx_file = f"{WALL_DIR}/{STYLE}{TYPE}/{STYLE}{TYPE}.slx"
    input_image_dir= f"{WALL_DIR}/{STYLE}{TYPE}/"

    output_slx_file = f"{WALL_DIR_OUTPUT}/{STYLE}{TYPE}/{STYLE}{TYPE}.slx"
    output_image_dir= f"{WALL_DIR_OUTPUT}/{STYLE}{TYPE}/"

    expand_images_and_slx_wall(input_slx_file=input_slx_file,
                               input_image_dir=input_image_dir,
                               output_slx_file=output_slx_file,
                               output_image_dir=output_image_dir,
                               reference=None)



if __name__ == '__main__':
    #process_photon()
    #process_legion_idle()
    #process_phalanx_idle()
    #process_phalanx_death()
    #process_phalanx_walk()
    #process_phalanx_decay()
    #process_phalanx_attack()
    #process_composite_attack()
    #process_composite_death()
    #process_phalanx_decay_org()
    # process_composite_decay()
    # process_composite_walk()
    #process_composite_idle()
    # process_improved_idle()
    # process_improved_walk()
    # process_improved_decay()
    # process_improved_attack()
    # process_improved_death()


    # process_bowman_death()
    # process_bowman_decay()
    # process_bowman_walk()
    # b=bowman()
    # process_bowman_attack()
    #process_bowman_idle()
    #rocess_bush()
    #process_palm()

    # process_hoplite_idle()
    # process_hoplite_death()
    # process_hoplite_walk()
    # process_hoplite_attack()
    #process_bush_scale()

    #process_boar()
    #process_priest()
    #process_rhino()
    #process_elephant()

    #process_mandala()
    # process_mandala_onager()
    #process_mandala_mameluke()
    #process_mandala_mameluke_elite()
    #process_mandala_mameluke_elite_sld()
    #process_mandala_chicken_herd_sld()
    #process_priest_range()
    #process_priest_treb()

    #process_mandala()
    process_priest_farms_tc()
    #process_priest_farms_mill()
    #process_other_mill_farms()
    #
    #process_other_tc_farms()
    #process_other_mill_farms()
    #process_other_mill_farms_folwark()
    #process_priest_aztec()
    #process_priest_carry()
    #process_priest_carry_animated()
    #process_priest_region("orie")
    #process_priest_region_sld()


    #process_wall()
    #process_wall_x2()
