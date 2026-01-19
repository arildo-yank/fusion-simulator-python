"""
Arquivo: physics/plasma/transport.py
Descrição: Calcula propriedades de transporte e confinamento do plasma.
"""
import numpy as np


class PlasmaTransportSolver:
    def __init__(self, specs):
        self.specs = specs

    def calculate_beta_toroidal(self, pressure_Pa, Bt):
        """
        Calcula o Beta Toroidal (eficiência de confinamento).
        Razão entre pressão do plasma e pressão magnética.
        """
        mu0 = 4 * np.pi * 1e-7
        magnetic_pressure = (Bt ** 2) / (2 * mu0)

        if magnetic_pressure == 0:
            return 0.0

        beta = pressure_Pa / magnetic_pressure
        return beta

    def calculate_energy_confinement(self, Ip, Bt, n, P_heat):
        """
        Estimativa simples do tempo de confinamento (Scaling Law).
        """
        # Lei de escala simplificada para ITER (IPB98y2)
        # tau ~ I^0.9 * B^0.15 * n^0.4 * P^-0.69
        try:
            tau = 0.0562 * (Ip ** 0.93) * (Bt ** 0.15) * ((n / 1e19) ** 0.41) * (P_heat ** -0.69)
            return max(0.01, tau)
        except:
            return 0.1