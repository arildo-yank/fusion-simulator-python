"""
Arquivo: physics/thermodynamics/energy_balance.py
Descrição: Equação de balanço de energia (0D).
"""
import numpy as np  # <--- O QUE FALTAVA
from config.constants import e
from physics.thermodynamics.bremsstrahlung import calculate_bremsstrahlung_loss


def calculate_energy_derivative(n, T_keV, P_aux_dens, tau_E):
    """
    Calcula dW/dt (Taxa de variação da densidade de energia).
    n: densidade (m-3)
    T_keV: Temperatura (keV)
    P_aux_dens: Potência auxiliar por volume (W/m3)
    tau_E: Tempo de confinamento (s)
    """
    # 1. Potência de Fusão (Aproximação simples para T < 25 keV)
    # Fórmula de Hively (simplificada) para taxa de reação D-T
    if T_keV < 1.0:
        rate = 0.0
    else:
        # Aqui usamos np.exp, por isso precisamos do import numpy as np
        rate = 3.68e-18 * (T_keV ** (-2 / 3)) * np.exp(-19.94 * (T_keV ** (-1 / 3)))

    # Energia da partícula alfa = 3.5 MeV = 5.6e-13 J
    E_alpha_J = 3.5e6 * e

    # Potência de fusão depositada (Alphas)
    # n_D * n_T = (n/2)*(n/2) = n^2/4
    P_alpha_dens = (n ** 2 / 4) * rate * E_alpha_J

    # 2. Perdas por Transporte (Condução/Convecção)
    # W = 3 * n * k * T
    W_dens = 3 * n * (T_keV * 1000 * e)
    P_transport_loss = W_dens / tau_E

    # 3. Perdas por Radiação
    P_rad_loss = calculate_bremsstrahlung_loss(n, T_keV)

    # Balanço Total
    # dW/dt = P_aux + P_alpha - P_transport - P_rad
    dW_dt = P_aux_dens + P_alpha_dens - P_transport_loss - P_rad_loss

    return dW_dt, P_alpha_dens, (P_transport_loss + P_rad_loss)