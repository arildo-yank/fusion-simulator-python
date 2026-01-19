"""
Arquivo: physics/thermodynamics/bremsstrahlung.py
Descrição: Cálculo de perdas radiativas por Bremsstrahlung.
           CORREÇÃO: Ajuste de escala para unidades SI (W/m^3).
"""
import numpy as np


def calculate_bremsstrahlung_loss(n_e, T_keV, Z_eff=1.5):
    """
    Calcula densidade de potência perdida por radiação de frenagem.
    Retorna: W/m^3

    Fórmula de Engenharia (Wesson/ITER):
    P_br [W/m3] = 5.35e3 * (n_20)^2 * Z_eff * sqrt(T_keV)
    Onde n_20 é a densidade em unidades de 10^20 m^-3
    """
    # Converter densidade para n_20 (unidades de 10^20)
    n_20 = n_e / 1.0e20

    # Evita raiz de número negativo
    if T_keV < 0: T_keV = 0.001

    # Constante calibrada para SI: 5350 W/m3 para n=1e20, T=1keV
    P_brems = 5350.0 * (n_20 ** 2) * Z_eff * np.sqrt(T_keV)

    return P_brems