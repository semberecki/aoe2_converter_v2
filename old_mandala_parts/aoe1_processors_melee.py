from units.hoplite import hoplite
from units.legion import legion
from units.mame_shah import mame_shah
from units.phalanx import phalanx
from utils import process_data, INPUT_DIR, OUTPUT_DIR_AOE1, INPUT_DIR_AOE1, OUTPUT_DIR


def generate_phalanx_idle():
    input_file = INPUT_DIR_AOE1 + phalanx.input_file_idle

    pattern = phalanx.pattern30
    output_file = INPUT_DIR_AOE1 +  phalanx.output_file_idle[0]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

    # input_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    # pattern = phalanx.pattern45_30
    # output_file = OUTPUT_DIR_AOE1+ phalanx.output_file_idle[0]
    # process_data(pattern, input_file, output_file, add_last=True)

def generate_phalanx_idle_longsword():
    input_file = INPUT_DIR_AOE1 + phalanx.input_file_idle

    pattern = phalanx.pattern30
    output_file = INPUT_DIR_AOE1 +  phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=False)

    input_file = INPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    pattern = phalanx.pattern30_60
    output_file = INPUT_DIR_AOE1+ phalanx.output_file_idle[1]
    process_data(pattern, input_file, output_file, add_last=False)


def generate_phalanx_attack():
    input_file = INPUT_DIR_AOE1 + phalanx.input_file_attack

    pattern = phalanx.pattern_30_attack
    output_file = INPUT_DIR_AOE1 +  phalanx.output_file_attack[0]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

def generate_phalanx_death():
    input_file = INPUT_DIR_AOE1 + phalanx.input_file_death

    pattern = phalanx.pattern30
    output_file = INPUT_DIR_AOE1 +  phalanx.output_file_death[0]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

def generate_phalanx_idle_large():
    input_file = phalanx.input_file_idle_x4

    pattern = phalanx.pattern30
    output_file =  phalanx.output_file_idle_x4[0]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

    # input_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    # pattern = phalanx.pattern45_30
    # output_file = OUTPUT_DIR_AOE1+ phalanx.output_file_idle[0]
    # process_data(pattern, input_file, output_file, add_last=True)


def generate_phalanx_walk():
    input_file = INPUT_DIR_AOE1 + phalanx.input_file_walk

    pattern = phalanx.pattern45
    # output_file = INPUT_DIR_AOE1 +  phalanx.output_file_walk[0]
    output_file = INPUT_DIR_AOE1 + phalanx.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = INPUT_DIR_AOE1 + phalanx.output_file_walk_temp[0]
    pattern = phalanx.pattern45_30
    output_file = INPUT_DIR_AOE1+ phalanx.output_file_walk[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_legion_idle():
    input_file = INPUT_DIR_AOE1 + legion.input_file_idle

    pattern = legion.pattern30
    output_file = INPUT_DIR_AOE1 +  legion.output_file_idle[0]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

    # input_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    # pattern = phalanx.pattern45_30
    # output_file = OUTPUT_DIR_AOE1+ phalanx.output_file_idle[0]
    # process_data(pattern, input_file, output_file, add_last=True)

def generate_legion_attack():
    input_file = INPUT_DIR + legion.input_file_attack

    pattern = legion.pattern45_30_attack_v2
    a=2
    output_file =  OUTPUT_DIR + legion.output_file_attack[2]
    #output_file = OUTPUT_DIR_AOE1 + phalanx.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=False, add_last=False)


def generate_hoplite_attack():
    input_file = INPUT_DIR_AOE1 + hoplite.input_file_attack

    pattern = hoplite.pattern45_30_v3
    output_file = INPUT_DIR_AOE1 +  hoplite.output_file_attack[2]
    #output_file = OUTPUT_DIR_AOE1 + hoplite.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)


def generate_mame_attack():
    #input_file = INPUT_DIR_AOE1 + mame_shah.input_file_attack
    input_file = "aoe1_converter/mandala_out/mame_sld/u_cav_hero_ismail_attackA_x2/u_cav_hero_ismail_attackA_x2.slx"

    #pattern = mame_shah.pattern30_60_v1
    pattern = mame_shah.pattern30_60_v14max
    file_name =  mame_shah.output_file_attack[14-1]
    print(len(pattern))
    #print(file_name)
    #output_file = INPUT_DIR_AOE1 + file_name
    output_file = "aoe1_converter/mandala_out/mame_sld/u_cav_hero_ismail_attackA_x2/u_cav_hero_ismail_attackA_x2_pattern.slx"
    #output_file = OUTPUT_DIR_AOE1 + hoplite.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=False )



def generate_hoplite_death():
    input_file = INPUT_DIR_AOE1 + hoplite.input_file_death

    pattern = hoplite.pattern30
    output_file = INPUT_DIR_AOE1 +  hoplite.output_file_death[0]
    #output_file = OUTPUT_DIR_AOE1 + hoplite.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)



def generate_hoplite_idle():
    input_file = INPUT_DIR_AOE1 + hoplite.input_file_idle

    pattern = hoplite.pattern45_30
    output_file = INPUT_DIR_AOE1 +  hoplite.output_file_idle[0]
    #output_file = OUTPUT_DIR_AOE1 + hoplite.output_file_idle_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True, add_last=True)

    # input_file = OUTPUT_DIR_AOE1 + hoplite.output_file_idle_temp[0]
    # pattern = hoplite.pattern45_30
    # output_file = OUTPUT_DIR_AOE1+ hoplite.output_file_idle[0]
    # process_data(pattern, input_file, output_file, add_last=True)

def generate_hoplite_walk():
    input_file = INPUT_DIR_AOE1 + hoplite.input_file_walk

    pattern = hoplite.pattern45
    # output_file = INPUT_DIR_AOE1 +  hoplite.output_file_walk[0]
    output_file = INPUT_DIR_AOE1 + hoplite.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = INPUT_DIR_AOE1 + hoplite.output_file_walk_temp[0]
    pattern = hoplite.pattern45_30
    output_file = INPUT_DIR_AOE1+ hoplite.output_file_walk[0]
    process_data(pattern, input_file, output_file, add_last=True)