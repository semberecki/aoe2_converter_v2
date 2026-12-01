from units.bowman import bowman
from utils import process_data


def generate_bowman_idle():
    pattern_nr = 1
    input_file = bowman.input_file_idle

    pattern = bowman.pattern60[pattern_nr - 1]
    output_file = bowman.output_file_idle[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_bowman_walk():
    input_file = bowman.input_file_walk

    pattern = bowman.pattern45
    output_file = bowman.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = bowman.output_file_walk_temp[0]
    pattern = bowman.pattern45_30
    output_file = bowman.output_file_walk[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_bowman_death():
    input_file = bowman.input_file_death

    pattern = bowman.pattern45
    output_file = bowman.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = bowman.output_file_walk_temp[0]
    pattern = bowman.pattern45_30
    output_file = bowman.output_file_death[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_bowman_attack():
    pattern_nr = 2
    input_file = bowman.input_file_attack

    pattern = bowman.pattern45
    output_file = bowman.output_file_attack_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = bowman.output_file_attack_temp[0]
    pattern = bowman.pattern45_30_attack[pattern_nr-1]
    output_file = bowman.output_file_attack[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_bowman_decay():
    pattern_nr = 1
    input_file = bowman.input_file_decay

    pattern = bowman.pattern30[pattern_nr - 1]
    output_file = bowman.output_file_decay[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)
