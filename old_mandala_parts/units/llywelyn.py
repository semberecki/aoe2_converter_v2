from utils import INPUT_DIR, OUTPUT_DIR


class llwelyn():
    attack_pattern = [

        [1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
         6, 6, 7, 7, 8, 8, 9, 9, 10, 10,
         11, 12, 13, 14, 15,
         16, 17, 18, 19, 20,
         21, 22, 23, 24, 25,
         26, 27, 28, 29, 30,
         30, 30, 30, 30, 30],

        [1, 1, 2, 2, 3, 3, 4, 4, 5, 5,
         6, 6, 7, 7, 8,
         9, 10, 11, 12, 13,
         14, 15, 16, 17, 18,
         19, 20, 21, 22, 23,
         23, 24, 24, 25, 25,
         26, 26, 27, 27, 28,
         28, 29, 29, 30, 30]

    ]
    # lwenyt ma 16 - w dol,(chyba najnatrualniejsza) ewneutalnie 15 ale wpoprzek . 30->45
    # czempion ma 21(45) (w poprzek), 22, w dol i 23 dol 2 dopiero atak
    # czyli wybor 16(30)->23 (45)
    # w oryginalnym modzie 5pierwszych jest zdublowany i 10 ostatnich
    input_file_attack = "u_inf_hero_llywelyn_attackA_x2.slx"
    output_file_attack = ["v1_u_inf_champion_attackA_x2.slx",
                          "v2_u_inf_champion_attackA_x2.slx"]

    idle_pattern = [

        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
         1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]

    ]
    input_file_idle_b = "u_inf_hero_llywelyn_idleA_x2.slx"
    output_file_idle_b = ["v1_u_inf_champion_idleA_x2.slx"]
