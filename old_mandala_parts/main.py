# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
from aoe1_processors_bowman import generate_bowman_idle, generate_bowman_walk, generate_bowman_death, \
    generate_bowman_attack
from aoe1_processors_composite import generate_composite_idle, generate_composite_walk, generate_composite_death, \
    generate_composite_attack
from aoe1_processors_improved import generate_improved_idle, generate_improved_walk, generate_improved_death, \
    generate_improved_attack
from aoe1_processors_melee import generate_phalanx_idle, generate_legion_idle, generate_phalanx_idle_large, \
    generate_phalanx_attack, generate_phalanx_death, generate_phalanx_walk, generate_legion_attack, \
    generate_phalanx_idle_longsword, generate_hoplite_attack, generate_hoplite_idle, generate_hoplite_death, \
    generate_hoplite_walk, generate_mame_attack

from aoe2_processors import generate_pattern_llwelyn_attack, generate_pattern_vytuatas_idle_a, \
    generate_pattern_vytuatas_idle_c, generate_pattern_kotyan_idle_a, generate_pattern_llwelyn_idle, \
    generate_pattern_ataulf_attack, generate_pattern_kotyan_attack, generate_pattern_gilbert_idle_a, \
    generate_pattern_gilbert_idle_c, generate_pattern_frankish_paladin_attack, \
    generate_pattern_frankish_paladin_cavalier_attack, generate_pattern_frankish_paladin_cavalier_idle_a, \
    generate_pattern_frankish_paladin_cavalier_idle_c, generate_pattern_jarl_mameluke_idle_a, \
    generate_pattern_jarl_mameluke_attack_a


#champion atakuje przy 23

def helper_generator():
    result_list = list()
    for x in range(1, 31, 1):
        result_list.append(x)
        result_list.append(x)

        # if x <6:
        #     result_list.append(x)
        #     result_list.append(x)
        # else:
        #     result_list.append(x)
    # for x in range(1, 31, 1):
    #     result_list.append(x)
    print(result_list)
    print(len(result_list))

def helper_generator_v2():
    result_list = list()
    idx=0
    while idx<60:
        for x in range(1, 4, 1):
            result_list.append(x)
            result_list.append(x)
            result_list.append(x)

            idx+=3
        for x in range(3, 0, -1):
            result_list.append(x)
            result_list.append(x)
            result_list.append(x)

            idx+=3
        # if x <6:
        #     result_list.append(x)
        #     result_list.append(x)
        # else:
        #     result_list.append(x)
    # for x in range(1, 31, 1):
    #     result_list.append(x)
    print(result_list)
    print(len(result_list))

def helper_generator_v3():
    result_list = list()
    for x in range(1, 31, 1):
        result_list.append(x)
        result_list.append(x)
    print(result_list)
    print(len(result_list))

if __name__ == '__main__':
    helper_generator()
    #helper_generator_v3()
    #generate_pattern_guiscard_attack()
    #generate_pattern_guiscard_idle()
    # generate_pattern_frankish_paladin_cavalier_attack()
    # generate_pattern_frankish_paladin_cavalier_idle_a()
    # generate_pattern_frankish_paladin_cavalier_idle_c()

    #generate_pattern_jarl_mameluke_idle_a()
    #generate_pattern_jarl_mameluke_attack_a()
    #generate_pattern_asian_attack()
    #generate_pattern_kotyan_attack()
    #generate_composite_idle()
    #generate_composite_walk()
    #generate_composite_death()
    #generate_composite_attack()
    #generate_pattern_llwelyn_attack()
    #generate_phalanx_idle()
    # generate_pattern_vytuatas_idle_a()
    # generate_pattern_vytuatas_idle_c()
    #generate_pattern_gilbert_idle_a()
    #generate_pattern_gilbert_idle_c()

    #generate_pattern_kotyan_idle_a()
    # generate_pattern_llwelyn_attack()
    #generate_pattern_llwelyn_idle()
    #4generate_pattern_ataulf_attack()
    #generate_legion_attack()

    #generate_phalanx_idle_large()
    #generate_phalanx_idle_large()
    # generate_phalanx_idle()
    #generate_phalanx_attack()
    #generate_phalanx_idle()
    #generate_phalanx_death()
    #generate_phalanx_walk()

    #generate_improved_idle()
    # generate_improved_walk()
    # generate_improved_death()
    # generate_improved_attack()
    
    # generate_bowman_idle()
    # generate_bowman_walk()
    # generate_bowman_death()
    # generate_bowman_attack()
    #generate_phalanx_idle_longsword()
    
    #generate_hoplite_attack()
    # generate_hoplite_idle()
    # generate_hoplite_death()
    # generate_hoplite_walk()

    generate_mame_attack()
    a=2
