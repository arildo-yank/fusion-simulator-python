"""
SEÇÕES DE CHOQUE DE FUSÃO NUCLEAR
Implementação da parametrização de Bosch-Hale (1992).
Calcula a taxa de reação <sigma*v> (m^3/s) baseada na temperatura (keV).
"""
import numpy as np

# Importar constantes corrigidas
try:
    from config.constants import K_BOLTZMANN as k_B, E_CHARGE as e
    HAS_CONSTANTS = True
except ImportError:
    # Valores padrão se não encontrar as constantes
    k_B = 1.38064852e-23      # Constante de Boltzmann (J/K)
    e = 1.60217662e-19        # Carga do elétron (C)
    HAS_CONSTANTS = False


def calculate_sigmav_dt(T_keV):
    """
    Calcula a reatividade <sigma*v> para a reação Deutério-Trítio (D-T).

    Parâmetros:
        T_keV (float ou np.array): Temperatura iônica em keV.

    Retorno:
        float: Taxa de reação em m^3/s.
    """
    # Coeficientes Bosch-Hale para D-T (Nuclear Fusion, Vol. 32, No. 4 (1992))
    C1 = 1.17302e-9
    C2 = 1.51361e-2
    C3 = 7.51886e-2
    C4 = 4.60643e-3
    C5 = 1.35000e-2
    C6 = -1.06750e-4
    C7 = 1.36600e-5

    Bg = 34.3827  # Raio de Gamow (keV^(1/2))

    # Garantir que T seja um array numpy para operações vetorizadas
    T = np.asarray(T_keV, dtype=np.float64)

    # Evitar divisão por zero ou temperaturas negativas
    T = np.maximum(T, 1e-3)

    # Variável auxiliar theta
    # Fórmula: T / (1 - (T*(C2 + T*(C4 + T*C6))) / (1 + T*(C3 + T*(C5 + T*C7))))
    numerador = T * (C2 + T * (C4 + T * C6))
    denominador = 1.0 + T * (C3 + T * (C5 + T * C7))
    theta = T / (1.0 - (numerador / denominador))

    # Variável auxiliar xi (xi = (Bg^2 / (4*theta))^(1/3))
    xi = (Bg ** 2 / (4.0 * theta)) ** (1.0 / 3.0)

    # Cálculo final da reatividade <sigma*v> (cm^3/s)
    # sigmav = C1 * theta * sqrt(xi / (m_rc * c^2 * T^3)) * exp(-3*xi)
    # A fórmula Bosch-Hale simplificada já inclui as constantes apropriadas
    sigmav_cm3s = C1 * theta * np.sqrt(xi / (T ** 3)) * np.exp(-3.0 * xi)

    # Converter cm^3/s para m^3/s (fator 1e-6)
    sigmav_m3s = sigmav_cm3s * 1e-6

    # Garantir que valores muito baixos não sejam negativos devido a erros numéricos
    sigmav_m3s = np.maximum(sigmav_m3s, 0.0)

    # Retornar escalar se a entrada foi escalar
    if np.isscalar(T_keV):
        return float(sigmav_m3s)
    else:
        return sigmav_m3s


def calculate_fusion_power_density(n_D, n_T, T_keV):
    """
    Calcula a densidade de potência de fusão (Watts/m^3).
    P_fus = n_D * n_T * <sigma*v> * E_fusion

    Parâmetros:
        n_D (float): Densidade de deutério (m^-3)
        n_T (float): Densidade de trítio (m^-3)
        T_keV (float): Temperatura iônica em keV

    Retorno:
        float: Densidade de potência de fusão em W/m^3
    """
    # Energia por reação D-T: 17.6 MeV = 17.6e6 eV
    # Convertendo para Joules: 1 eV = 1.60217662e-19 J
    E_fusion_per_reaction = 17.6e6 * e  # Joules

    # Calcular <sigma*v>
    sigmav = calculate_sigmav_dt(T_keV)

    # Densidade de potência de fusão
    P_density = n_D * n_T * sigmav * E_fusion_per_reaction

    return P_density


def calculate_reaction_rate(n_D, n_T, T_keV):
    """
    Calcula a taxa de reações de fusão por unidade de volume (reações/m³/s).

    R = n_D * n_T * <sigma*v>
    """
    sigmav = calculate_sigmav_dt(T_keV)
    return n_D * n_T * sigmav


def optimal_temperature_for_dt():
    """
    Retorna a temperatura ótima para reação D-T.

    Retorno:
        float: Temperatura ótima em keV
    """
    return 10.0  # keV (temperatura ótima para D-T)


def get_sigmav_table():
    """
    Retorna uma tabela de <sigma*v> vs temperatura para D-T.

    Retorno:
        dict: Dicionário com temperaturas e reatividades
    """
    temperatures = np.logspace(-1, 2, 50)  # 0.1 keV a 100 keV
    sigmav_values = calculate_sigmav_dt(temperatures)

    return {
        'temperatures': temperatures,
        'sigmav': sigmav_values,
        'optimal_T': optimal_temperature_for_dt(),
        'max_sigmav': np.max(sigmav_values)
    }


def calculate_q_value(T_keV):
    """
    Calcula o fator Q da fusão (energia produzida / energia investida).
    Q = P_fus / P_heating

    Parâmetros:
        T_keV (float): Temperatura em keV

    Retorno:
        float: Estimativa do fator Q
    """
    # Para simplificação, vamos assumir que a potência de aquecimento
    # é proporcional à temperatura
    sigmav = calculate_sigmav_dt(T_keV)

    # Fator Q simplificado: proporcional a <sigma*v> * T
    Q = sigmav * T_keV * 1e20  # Fator de escala arbitrário

    return Q


# Funções para outras reações de fusão (opcionais)
def calculate_sigmav_dd(T_keV, reaction='D(D,n)He3'):
    """
    Calcula <sigma*v> para reações D-D.

    Parâmetros:
        T_keV (float): Temperatura em keV
        reaction (str): Tipo de reação D-D:
            'D(D,n)He3'  -> D + D -> n + He³ + 3.27 MeV
            'D(D,p)T'    -> D + D -> p + T + 4.03 MeV

    Retorno:
        float: <sigma*v> em m³/s
    """
    # Coeficientes aproximados para reações D-D
    # Estes são valores simplificados
    if reaction == 'D(D,n)He3':
        # Valores aproximados
        A = 5.6e-16
        B = 20.0
    else:  # 'D(D,p)T'
        A = 4.8e-16
        B = 20.0

    T = np.maximum(T_keV, 1e-3)

    # Fórmula simplificada para D-D
    sigmav_m3s = A * T**2 / (B + T**3) * np.exp(-20/T**(1/3))

    return sigmav_m3s


def calculate_sigmav_dhe3(T_keV):
    """
    Calcula <sigma*v> para reação D-He³.
    D + He³ -> p + α + 18.3 MeV

    Parâmetros:
        T_keV (float): Temperatura em keV

    Retorno:
        float: <sigma*v> em m³/s
    """
    T = np.maximum(T_keV, 1e-3)

    # Coeficientes aproximados para D-He³
    # Fórmula semi-empírica
    sigmav_m3s = 2.5e-21 * T**1.5 * np.exp(-68/T**(1/3))

    return sigmav_m3s


if __name__ == "__main__":
    # Teste das funções
    print("Teste das funções de seções de choque de fusão")
    print("=" * 50)

    # Testar em diferentes temperaturas
    test_temperatures = [1.0, 5.0, 10.0, 20.0, 50.0]

    print("Temperatura (keV) | <sigma*v> (m³/s)")
    print("-" * 40)

    for T in test_temperatures:
        sigmav = calculate_sigmav_dt(T)
        print(f"{T:15.1f} | {sigmav:.3e}")

    print("\nExemplo de cálculo de potência de fusão:")
    n_D = 5e20  # m^-3
    n_T = 5e20  # m^-3
    T = 10.0    # keV

    P_density = calculate_fusion_power_density(n_D, n_T, T)
    print(f"n_D = {n_D:.1e} m^-3")
    print(f"n_T = {n_T:.1e} m^-3")
    print(f"T = {T:.1f} keV")
    print(f"P_fus = {P_density:.3e} W/m³")
    print(f"P_fus total (volume 10 m³) = {P_density * 10:.3e} W")