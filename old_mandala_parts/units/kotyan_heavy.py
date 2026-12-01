# heavy archer 60 ramek i wypuszcza przy 34, kotyan 45 ramek i wypuscza przy 26

from utils import INPUT_DIR, OUTPUT_DIR


# sekwencje idle odpuszcz
class kotyan():
    attack_pattern = [
        [1, 2, 3, 3, 4,
         5, 6, 6, 7, 8,
         9, 9, 10, 11, 12,
         12, 13, 14, 15, 15,
         16, 17, 18, 18, 19,
         20, 21, 21, 22, 23,
         24, 24, 25, 26, 27,
         28, 29, 30, 31, 32,
         33, 34, 35, 36, 37, 38, 39, 40,
         41, 42, 43, 44, 45],
        # sewkencja co trzecia potem - niedokonczona
        [1, 1, 2, 3, 4,
         4, 5, 6, 7, 7,
         8, 9, 10, 10, 11,
         12, 13, 13, 14, 15,
         16, 16, 17, 18, 19,
         19, 20, 21, 22, 22,  # tu jest 30
         23, 24, 25, 26, 27,
         28, 29, 30, 31, 32,
         33, 34, 35, 36, 37,
         38, 39, 40, 41, 41,
         42, 42, 43, 43, 44,
         44, 45, 45, 45, 45
         ],
        # sekwencja co trzecia od 1, ta wygląda naturalniej, bardziej rozlozone duplikaty sa, a on trzyma lejce
        [1, 1, 2, 3, 4,
         4, 5, 6, 7, 7,
         8, 9, 10, 10, 11,
         12, 13, 13, 14, 15,
         16, 16, 17, 18, 19,
         19, 20, 21, 22, 22,  # tu jest 30
         23, 24, 25, 26, 27,
         28, 29, 30, 31, 32,
         33, 34, 35, 36, 37,
         38, 39, 40, 41, 42,
         42, 43, 43, 44, 44,
         45, 45, 45, 45, 45
         ],  # koncóowka wydłużonazona,
        [1, 1, 2, 2, 3,
         3, 4, 4, 5, 5,
         6, 6, 7, 7, 8,
         8, 9, 10, 11, 12,
         13, 14, 15, 16, 17,
         18, 19, 20, 21, 22,  # tu jest 30
         23, 24, 25, 26, 27,
         28, 29, 30, 31, 32,
         33, 34, 35, 36, 37,
         38, 39, 40, 41, 41,
         42, 42, 43, 43, 44,
         44, 45, 45, 45, 45
         ],
        # poczatek powielony, i koncowka tez ale ostatnia wiecej razy
    ]
    # wybrany pattern nr 2/4 - w sensie chyba wybrany v4 mimo ze sa podobne
    input_file_attack = "u_cav_hero_kotyan_attackA_x2.slx"
    output_file_attack = ["v1_u_cav_archer_heavy_attackA_x2.slx",
                          "v2_u_cav_archer_heavy_attackA_x2.slx",
                          "v3_u_cav_archer_heavy_attackA_x2.slx",
                          "v4_u_cav_archer_heavy_attackA_x2.slx"]
    idle_pattern_a = [
        [1, 1, 1, 1, 1,
         1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
         31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45,
         45, 45, 45, 45, 45, 45, 45, 45, 45, 45],

        [
            1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29,
            30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45,
            1, 2, 3, 4, 5, 6, 7, 7, 6, 5, 4, 3, 2, 1, 45]

    ]
    # pattern b nie jest wogole wyzwalany,
    # ostatecznie idle wrocilo do oryginalu czyli v0, rownomierny up sampling 45 do 60
    input_file_idle_a = "u_cav_hero_kotyan_idleA_x2.slx"
    output_file_idle_a = ["v1_u_cav_archer_heavy_idleA_x2.slx",
                          "v2_u_cav_archer_heavy_idleA_x2.slx"]
