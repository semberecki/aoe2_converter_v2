from units.improved import improved
from utils import process_data


def generate_improved_idle():
    pattern_nr = 1
    input_file = improved.input_file_idle

    pattern = improved.pattern60[pattern_nr - 1]
    output_file = improved.output_file_idle[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_improved_walk():
    input_file = improved.input_file_walk

    pattern = improved.pattern45
    output_file = improved.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = improved.output_file_walk_temp[0]
    pattern = improved.pattern45_30
    output_file = improved.output_file_walk[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_improved_death():
    input_file = improved.input_file_death

    pattern = improved.pattern45
    output_file = improved.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = improved.output_file_walk_temp[0]
    pattern = improved.pattern45_30
    output_file = improved.output_file_death[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_improved_attack():
    pattern_nr = 2
    input_file = improved.input_file_attack

    pattern = improved.pattern45
    output_file = improved.output_file_attack_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = improved.output_file_attack_temp[0]
    pattern = improved.pattern45_30_attack[pattern_nr-1]
    output_file = improved.output_file_attack[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_improved_decay():
    pattern_nr = 1
    input_file = improved.input_file_decay

    pattern = improved.pattern30[pattern_nr - 1]
    output_file = improved.output_file_decay[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)
