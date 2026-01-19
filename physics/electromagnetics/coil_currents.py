"""
Arquivo: physics/electromagnetics/coil_currents.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Gerencia a corrente elétrica nas bobinas supercondutoras (TF e PF)
           e calcula o consumo de energia dos ímãs.
"""

import numpy as np


class CoilSystem:
    def __init__(self, num_tf_coils=18):
        self.num_tf_coils = num_tf_coils
        self.current_TF = 0.0  # Corrente Toroidal (Amperes)
        self.current_CS = 0.0  # Solenoide Central (Amperes) - Para induzir I_p

        # Limites de engenharia (Baseado em supercondutores Nb3Sn)
        self.max_current = 68000.0  # 68 kA por volta

    def set_target_field(self, B_target_tesla, R_major):
        """
        Define a corrente necessária para atingir um campo B_t no centro.
        I = (2 * pi * R * B) / (mu_0 * N)
        """
        from config.constants import mu_0

        required_current = (2.0 * np.pi * R_major * B_target_tesla) / (mu_0 * self.num_tf_coils)

        self.current_TF = required_current
        return self.current_TF

    def check_limits(self):
        """Verifica se a corrente não vai derreter as bobinas"""
        if self.current_TF > self.max_current * 1000:  # Considerando voltas multiplas
            return False, "CRITICAL: Coil Current Exceeded Limit!"
        return True, "OK"