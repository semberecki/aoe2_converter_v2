from utils import INPUT_DIR, OUTPUT_DIR


class guiscard():
    attack_pattern = [
        # attak jest na 35 klatce, a scout ma atak przy 16 czyli polowie
        # atak  35 jako 16, symetryczna końcówka
        [1, 5, 9, 11, 13,
         15, 17, 19, 21, 23,
         25, 27, 29, 31, 33,
         35, 36, 37, 38, 39,
         40, 41, 42, 42, 43,
         43, 44, 44, 45, 45],
        # atak przy 35, końcówka rozciągnięta
        [1, 5, 9, 11, 13,
         15, 17, 19, 21, 23,
         25, 27, 29, 31, 33,
         35, 36, 37, 38, 39,
         40, 41, 41, 42, 43,
         44, 44, 45, 45, 45],
        # atak przy 36, końcowka rozciągnieta
        [1, 9, 11, 13, 15,
         17, 19, 21, 23, 25,
         27, 29, 31, 33, 35,
         36, 37, 38, 39, 40,
         40, 41, 41, 42, 43,
         44, 44, 45, 45, 45],
        # atak przy 36, końcowka symetryczna
        [1, 9, 11, 13, 15,
         17, 19, 21, 23, 25,
         27, 29, 31, 33, 35,
         36, 37, 38, 39, 40,
         41, 41, 42, 42, 43,
         43, 44, 44, 45, 45],
        [1, 5, 9, 11, 13,
         15, 17, 19, 21, 23,
         25, 27, 29, 31, 33,
         35, 36, 37, 38, 39,
         40, 41, 41, 42, 43,
         44, 45, 45, 45, 45],
        # atak przy 35, ostatnia ramka dluga, wybrany 5
    ]
    # picentrum skoku jest w od 5-9-13 i 20-27-31, koń najwyzej ma glowe, wybrany pattern 2, zostawi oryginal, najbardziej jest naturalny
    idle_pattern = [
        [1, 2, 3, 4, 5,
         6, 7, 7, 8, 8,
         9, 9, 9, 10, 10,
         11, 12, 13, 14, 15,
         16, 17, 18, 19, 20,
         21, 22, 23, 23, 24,
         24, 25, 25, 26, 26,
         27, 27, 27, 28, 28,
         29, 29, 30, 30, 31,
         31, 32, 33, 34, 35,
         36, 37, 38, 39, 40,
         41, 42, 43, 44, 45],
        [1, 2, 3, 4, 5,
         6, 7, 8, 8, 9,
         9, 10, 10, 11, 11,
         12, 13, 14, 15, 16,
         17, 18, 19, 20, 21,
         21, 22, 22, 23, 23,
         24, 24, 25, 25, 26,
         26, 27, 27, 28, 28,
         29, 29, 30, 30, 31,
         31, 32, 33, 34, 35,
         36, 37, 38, 39, 40,
         41, 42, 43, 44, 45]
    ]

    input_file_attack = "u_cav_hero_robert_guiscard_attackA_x2.slx"
    output_file_attack = ["guis_v1.slx_input",
                          "guis_v2.slx_input",
                          "guis_v3.slx_input",
                          "guis_v4.slx_input",
                          "guis_v5.slx"]

    input_file_idle_b = "u_cav_hero_robert_guiscard_idleB_x2.slx"
    output_file_idle_b = ["aoe2_slx_output/v1_u_cav_scout_idleB_x2.slx",
                          "aoe2_slx_output/v2_u_cav_scout_idleB_x2.slx"]
