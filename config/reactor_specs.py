"""
Arquivo: config/reactor_specs.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Especificações de engenharia do Tokamak.
"""


class ReactorSpecs:
    def __init__(self):
        # Geometria
        self.R_major = 6.2
        self.a_minor = 2.0
        self.elongation = 1.7
        self.triangularity = 0.33
        self.epsilon = self.a_minor / self.R_major

        # Engenharia
        self.n_tf_coils = 18
        self.has_limiter = False

        # Eletromagnetismo
        self.B_toroidal = 5.3
        self.I_plasma = 12.0e6

        # Operação
        self.Volume = 837.0
        self.SurfaceArea = 678.0

    def q_profile(self, rho_norm):
        """
        Perfil de Fator de Segurança q(r).
        Define o quão torcidas são as linhas de campo.
        rho_norm: 0 (centro) a 1 (borda)
        """
        # q0 = 1.0 (centro), qa = 3.0 (borda)
        return 1.0 + 2.0 * (rho_norm ** 2)