"""
Arquivo: config/constants.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Constantes físicas fundamentais e parâmetros do FusionSim2.
           Adaptado para incluir m_e e alinhar com a geometria do visualizador 3D.
"""
import math
import numpy as np

# ============================================================================
# PARÂMETROS FÍSICOS FUNDAMENTAIS
# ============================================================================

E_CHARGE = 1.60217663e-19           # Carga do elétron (C)
M_ELECTRON = 9.10938356e-31         # Massa do elétron (kg) <-- ADICIONADO (CRÍTICO)
M_PROTON = 1.6726219e-27            # Massa do próton (kg)
M_NEUTRON = 1.67492749804e-27       # Massa do nêutron (kg)
K_BOLTZMANN = 1.380649e-23          # Constante de Boltzmann (J/K)
MU_0 = 4 * np.pi * 1e-7             # Permeabilidade magnética (T*m/A)
EPSILON_0 = 8.854187817e-12         # Permissividade elétrica (F/m)
C_LIGHT = 299792458                 # Velocidade da luz (m/s)

# Massas de Isótopos (Fusão)
M_DEUTERIUM = 3.343583719e-27       # Massa do Deutério (kg)
M_TRITIUM = 5.00826708e-27          # Massa do Trítio (kg)

# Conversões
EV_TO_KELVIN = 11604.5              # 1 eV = 11604.5 K
KEV_TO_JOULE = 1000 * E_CHARGE      # 1 keV em Joules

# ============================================================================
# GEOMETRIA DO TOKAMAK (Sincronizado com view_3d_advanced.py)
# ============================================================================

# Valores atualizados para bater com o visualizador 3D (ITER Scale)
MAJOR_RADIUS = 6.2                  # Raio maior R0 (m)
MINOR_RADIUS = 2.0                  # Raio menor a (m)
ELONGATION = 1.7                    # Alongamento kappa
TRIANGULARITY = 0.33                # Triangularidade delta
ASPECT_RATIO = MAJOR_RADIUS / MINOR_RADIUS

# Volume e Área (Aproximação D-Shape)
PLASMA_VOLUME = 837.0               # m³
PLASMA_AREA = 678.0                 # m²

# ============================================================================
# PARÂMETROS DE OPERAÇÃO PADRÃO
# ============================================================================

# Campo Magnético
DEFAULT_B_T = 5.3                   # Campo toroidal padrão (T)
B_T_MIN = 0.1
B_T_MAX = 15.0

# Corrente de Plasma
DEFAULT_I_P = 12.0                  # Corrente de plasma padrão (MA)
I_P_MIN = 0.1
I_P_MAX = 25.0

# Densidade
DEFAULT_N_E = 1.0                   # Densidade (10^20 m^-3)
N_E_MIN = 0.1
N_E_MAX = 10.0

# ============================================================================
# LIMITES DE SEGURANÇA
# ============================================================================

# Limite de Greenwald (densidade)
GREENWALD_LIMIT = DEFAULT_I_P / (math.pi * MINOR_RADIUS**2) # 10^20 m^-3

# Limite de Troyon (beta %)
TROYON_LIMIT = 2.8 * DEFAULT_I_P / (DEFAULT_B_T * MINOR_RADIUS)

# Fator de Segurança q95
Q_MIN = 2.0
Q_MAX = 10.0
DEFAULT_Q = 3.0

# ============================================================================
# CONSTANTES DE FUSÃO
# ============================================================================

DT_FUSION_ENERGY_J = 17.6e6 * E_CHARGE  # 17.6 MeV em Joules

# ============================================================================
# CONFIGURAÇÃO VISUAL
# ============================================================================

COLOR_PLASMA_CORE = (1.0, 1.0, 1.0, 1.0)
COLOR_PLASMA_EDGE = (0.8, 0.2, 1.0, 0.5)
COLOR_VESSEL = (0.2, 0.2, 0.3, 0.3)

# ============================================================================
# ALIASES (Compatibilidade com simulação física)
# ============================================================================

# Estes nomes são usados pelo simulation_loop.py e transport.py
e = E_CHARGE
m_e = M_ELECTRON    # <-- CRÍTICO: Faltava isso antes
m_p = M_PROTON
m_n = M_NEUTRON
k_B = K_BOLTZMANN
c = C_LIGHT
mu_0 = MU_0
epsilon_0 = EPSILON_0

m_D = M_DEUTERIUM
m_T = M_TRITIUM
keV_to_J = KEV_TO_JOULE

# Atalhos geométricos
R0 = MAJOR_RADIUS
a0 = MINOR_RADIUS
kappa = ELONGATION
delta = TRIANGULARITY

"""
Arquivo: config/constants.py
Descrição: Todas as constantes físicas fundamentais para a simulação.
"""
import numpy as np

# Constantes Fundamentais (SI)
e = 1.60217663e-19        # Carga elementar (C)
m_e = 9.10938356e-31      # Massa do elétron (kg)
m_p = 1.6726219e-27       # Massa do próton (kg)
m_n = 1.67492749804e-27   # Massa do nêutron (kg)
k_B = 1.380649e-23        # Constante de Boltzmann (J/K)
c = 299792458             # Velocidade da luz (m/s)
h = 6.62607015e-34        # Constante de Planck (J*s) <--- FALTAVA ESTA
mu_0 = 4 * np.pi * 1e-7   # Permeabilidade do vácuo
epsilon_0 = 8.8541878e-12 # Permissividade do vácuo

# Fusão
m_D = 3.343583719e-27     # Deutério
m_T = 5.00826708e-27      # Trítio
E_fusion_DT = 17.6e6 * e  # 17.6 MeV em Joules

# Conversões e Outros
keV_to_J = 1000 * e