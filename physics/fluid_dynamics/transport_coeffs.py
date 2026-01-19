"""
Arquivo: physics/fluid_dynamics/transport_coeffs.py
Descrição: Cálculo de coeficientes de transporte e tempo de confinamento.
"""
import math


def calculate_confinement_time(H_factor, Ip_MA, Bt_T, ne_19, P_heat_MW, R, epsilon, kappa):
    """
    Lei de escala ITER IPB98(y,2) para modo H.
    Retorna tau_E (segundos).
    """
    # Evita divisão por zero ou log de zero
    if P_heat_MW <= 0: P_heat_MW = 0.1
    if ne_19 <= 0: ne_19 = 0.1
    if Ip_MA <= 0: Ip_MA = 0.1

    M = 2.5  # Massa média (D-T)

    # Fórmula ITER IPB98(y,2)
    tau = 0.0562 * \
          (Ip_MA ** 0.93) * \
          (Bt_T ** 0.15) * \
          (ne_19 ** 0.41) * \
          (P_heat_MW ** -0.69) * \
          (R ** 1.97) * \
          (M ** 0.19) * \
          (kappa ** 0.78) * \
          (epsilon ** 0.58)

    return tau * H_factor