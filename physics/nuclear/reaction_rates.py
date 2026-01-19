"""
Arquivo: physics/nuclear/reaction_rates.py
Descrição: Taxas de reação nuclear D-T.
"""
import numpy as np


class FusionReactor:
    def __init__(self, volume):
        self.volume = volume

    def calculate_reaction_rate(self, n_D, n_T, T_keV):
        """
        Retorna taxa de reações por m^3 por segundo.
        """
        if T_keV < 1.0: return 0.0

        # Bosch-Hale parameterization (simplificada para Python puro)
        # Taxa <sigma v> em m^3/s

        # Usando aproximação logarítmica rápida para a faixa 1-100 keV
        # log10(<sv>) vs log10(T)

        # Aprox grosseira para teste (funciona bem entre 4 e 20 keV)
        # <sigma v> ~ 1e-22 m3/s a 10keV

        # Fórmula mais precisa (NRL Plasma Formulary)
        # Para D-T
        T = T_keV
        rate = 3.68e-18 * (T ** (-2 / 3)) * np.exp(-19.94 * (T ** (-1 / 3)))

        return n_D * n_T * rate