"""
Arquivo: physics/electromagnetics/magnetic_fields.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Calcula os vetores de campo magnético (B_toroidal e B_poloidal)
           baseado na geometria do Tokamak e na Lei de Ampère.
"""

import numpy as np
from config.constants import mu_0


class MagneticFieldProfile:
    def __init__(self, R0, a):
        """
        R0: Raio maior do toro (m)
        a: Raio menor do plasma (m)
        """
        self.R0 = R0
        self.a = a

    def get_toroidal_field(self, R, I_coils, N_coils):
        """
        Calcula o Campo Toroidal (Bt) em um raio R.
        Lei de Ampère: B = (mu_0 * N * I) / (2 * pi * R)

        Parâmetros:
            R (float): Distância do centro do toro (m)
            I_coils (float): Corrente em cada bobina toroidal (A)
            N_coils (int): Número de bobinas (ex: 18)
        """
        # Evita divisão por zero no centro geométrico
        R_safe = np.maximum(R, 0.001)

        Bt = (mu_0 * N_coils * I_coils) / (2.0 * np.pi * R_safe)
        return Bt

    def get_poloidal_field(self, r, I_plasma):
        """
        Calcula o Campo Poloidal (Bp) gerado pela própria corrente do plasma.
        Aproximação cilíndrica para alto q95.
        B_p = (mu_0 * I_p) / (2 * pi * r) na borda

        Parâmetros:
            r (float): Raio menor local (distância do centro do plasma)
            I_plasma (float): Corrente total do plasma (A)
        """
        r_safe = np.maximum(r, 0.001)

        # Perfil parabólico de corrente (mais corrente no núcleo)
        # J(r) ~ (1 - (r/a)^2)
        # Bp aumenta do centro até a borda
        if r_safe < self.a:
            Bp = (mu_0 * I_plasma * r_safe) / (2 * np.pi * self.a ** 2)
        else:
            # Fora do plasma, cai com 1/r
            Bp = (mu_0 * I_plasma) / (2 * np.pi * r_safe)

        return Bp

    def calculate_q_factor(self, R, r, Bt, Bp):
        """
        Calcula o Fator de Segurança (Safety Factor q).
        Mede a estabilidade. Se q < 2, o plasma colapsa (disrupção).
        q = (r * Bt) / (R * Bp)
        """
        # Evita divisão por zero
        if Bp == 0: return 999.0

        q = (r * Bt) / (R * Bp)
        return q