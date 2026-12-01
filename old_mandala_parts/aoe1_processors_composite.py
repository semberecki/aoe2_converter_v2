from units.composite import composite
from utils import process_data


def generate_composite_idle():
    pattern_nr = 1
    input_file = composite.input_file_idle

    pattern = composite.pattern60[pattern_nr - 1]
    output_file = composite.output_file_idle[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_composite_walk():
    input_file = composite.input_file_walk

    pattern = composite.pattern45
    output_file = composite.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = composite.output_file_walk_temp[0]
    pattern = composite.pattern45_30
    output_file = composite.output_file_walk[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_composite_death():
    input_file = composite.input_file_death

    pattern = composite.pattern45
    output_file = composite.output_file_walk_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = composite.output_file_walk_temp[0]
    pattern = composite.pattern45_30
    output_file = composite.output_file_death[0]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_composite_attack():
    pattern_nr = 2
    input_file = composite.input_file_attack

    pattern = composite.pattern45
    output_file = composite.output_file_attack_temp[0]
    process_data(pattern, input_file, output_file, aoe1=True)

    input_file = composite.output_file_attack_temp[0]
    pattern = composite.pattern45_30_attack[pattern_nr-1]
    output_file = composite.output_file_attack[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)


def generate_composite_decay():
    pattern_nr = 1
    input_file = composite.input_file_decay

    pattern = composite.pattern30[pattern_nr - 1]
    output_file = composite.output_file_decay[pattern_nr - 1]
    process_data(pattern, input_file, output_file, add_last=True)
