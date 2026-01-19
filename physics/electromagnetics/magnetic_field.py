"""
Arquivo: physics/electromagnetics/magnetic_fields.py
Descrição: Perfil magnético para cálculos 0D/1D.
"""
import numpy as np


class MagneticFieldProfile:
    def __init__(self, R0, a):
        self.R0 = R0
        self.a = a

    def get_poloidal_field(self, r, Ip_amps):
        """
        Calcula campo poloidal na borda (Lei de Ampere simplificada).
        Bp = mu0 * I / (2 * pi * r)
        """
        mu0 = 4 * np.pi * 1e-7
        if r == 0: return 0

        # Aproximação cilíndrica para a borda
        Bp = (mu0 * Ip_amps) / (2 * np.pi * r)

        # Fator de correção toroidal (aprox)
        return Bp