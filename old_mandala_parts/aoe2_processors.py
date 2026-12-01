from units.ataulf import ataulf
from units.frankish_paladin_to_paladin_or_cavalier import frankish
from units.gilbert_cavalier import gilbert
from units.guiscard import guiscard
from units.jarl import jarl
from units.kotyan_heavy import kotyan
from units.llywelyn import llwelyn
from units.vytuas import vytuatas
from utils import generate_attack_pattern, generate_idle_pattern, INPUT_DIR, \
    process_data, OUTPUT_DIR


def generate_pattern_guiscard_attack():
    generate_attack_pattern(guiscard, pattern_nr=5)


def generate_pattern_guiscard_idle_b():
    generate_idle_pattern(guiscard, pattern_nr=2)

def generate_pattern_jarl_mameluke_idle_a():
    generate_attack_pattern(jarl, pattern_nr=1)

def generate_pattern_jarl_mameluke_attack_a():
    generate_attack_pattern(jarl, pattern_nr=12)


def generate_pattern_frankish_paladin_attack():
    generate_attack_pattern(frankish, pattern_nr=4)

def generate_pattern_frankish_paladin_cavalier_attack():
    generate_attack_pattern(frankish, pattern_nr=5)

def generate_pattern_vytuatas_idle_a():
    pattern_nr = 2
    input_file = INPUT_DIR + vytuatas.input_file_idle_a
    pattern = vytuatas.idle_pattern_a[pattern_nr - 1]
    output_file = OUTPUT_DIR + vytuatas.output_file_idle_a[pattern_nr - 1]
    process_data(pattern, input_file, output_file)


def generate_pattern_vytuatas_idle_c():
    pattern_nr = 2
    input_file = INPUT_DIR + vytuatas.input_file_idle_b
    input_file2 = INPUT_DIR + vytuatas.input_file_idle_a

    pattern1 = vytuatas.idle_pattern_b1[pattern_nr - 1]
    pattern2 = vytuatas.idle_pattern_b2[pattern_nr - 1]
    output_file = OUTPUT_DIR + vytuatas.output_file_idle_c[pattern_nr - 1]

    process_data(pattern=pattern1, input_file=input_file, output_file=output_file,
                 add_last=False, aoe1=False, pattern2=pattern2, input2=input_file2)

def generate_pattern_frankish_paladin_cavalier_idle_a():
    pattern_nr = 6
    input_file = INPUT_DIR + frankish.input_file_idle_a
    pattern = frankish.idle_pattern_a[pattern_nr - 1]
    output_file = OUTPUT_DIR + frankish.output_file_idle_a[pattern_nr - 1]
    process_data(pattern, input_file, output_file)



def generate_pattern_frankish_paladin_cavalier_idle_c():
    pattern_nr = 6
    input_file = INPUT_DIR + frankish.input_file_idle_b
    input_file2 = INPUT_DIR + frankish.input_file_idle_a

    pattern1 = frankish.idle_pattern_b1[pattern_nr - 1]
    pattern2 = frankish.idle_pattern_b2[pattern_nr - 1]
    output_file = OUTPUT_DIR + frankish.output_file_idle_c[pattern_nr - 1]

    process_data(pattern=pattern1, input_file=input_file, output_file=output_file,
                 add_last=False, aoe1=False, pattern2=pattern2, input2=input_file2)


def generate_pattern_gilbert_idle_a():
    pattern_nr = 2
    input_file = INPUT_DIR + gilbert.input_file_idle_a
    pattern = gilbert.idle_pattern_a[pattern_nr - 1]
    output_file = OUTPUT_DIR + gilbert.output_file_idle_a[pattern_nr - 1]
    process_data(pattern, input_file, output_file)


def generate_pattern_gilbert_idle_c():
    pattern_nr = 2
    input_file = INPUT_DIR + gilbert.input_file_idle_b
    input_file2 = INPUT_DIR + gilbert.input_file_idle_a

    pattern1 = gilbert.idle_pattern_b1[pattern_nr - 1]
    pattern2 = gilbert.idle_pattern_b2[pattern_nr - 1]
    output_file = OUTPUT_DIR + gilbert.output_file_idle_c[pattern_nr - 1]

    process_data(pattern=pattern1, input_file=input_file, output_file=output_file,
                 add_last=False, aoe1=False, pattern2=pattern2, input2=input_file2)



def generate_pattern_kotyan_attack():
    generate_attack_pattern(kotyan, pattern_nr=4)


def generate_pattern_kotyan_idle_a():
    pattern_nr = 2
    input_file = INPUT_DIR + kotyan.input_file_idle_a
    pattern = kotyan.idle_pattern_a[pattern_nr - 1]
    output_file = OUTPUT_DIR + kotyan.output_file_idle_a[pattern_nr - 1]
    process_data(pattern, input_file, output_file)

def generate_pattern_llwelyn_attack():
    generate_attack_pattern(llwelyn, pattern_nr=2, crop_last=True)

def generate_pattern_llwelyn_idle():
    generate_idle_pattern(llwelyn, pattern_nr=1, crop_last=True)

def generate_pattern_ataulf_attack():
    generate_attack_pattern(ataulf, pattern_nr=1)