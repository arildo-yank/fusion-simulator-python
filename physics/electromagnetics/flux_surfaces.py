"""
Arquivo: physics/electromagnetics/flux_surfaces.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Calcula a geometria das superfícies de fluxo magnético (Flux Surfaces).
           Gera as coordenadas (R, Z) para visualização 2D do plasma.
"""
import numpy as np


class FluxSurfaceCalculator:
    def __init__(self, specs):
        self.R0 = specs.R_major
        self.a = specs.a_minor
        self.k = specs.elongation
        self.delta = specs.triangularity

    def generate_surface(self, rho_norm, n_points=100):
        """
        Gera coordenadas (R, Z) para uma superfície de fluxo específica.
        rho_norm: Raio normalizado (0.0 = centro, 1.0 = borda/separatrix)
        """
        theta = np.linspace(0, 2 * np.pi, n_points)

        # Raio menor local para esta superfície
        r = self.a * rho_norm

        # Equações paramétricas de um Tokamak (D-Shape)
        # R = R0 + r * cos(theta + delta * sin(theta))
        # Z = k * r * sin(theta)

        # Adiciona o "Shafranov Shift" (o centro magnético empurra para fora)
        # Shift empírico simples: deslocamento ~ r^2
        shafranov_shift = 0.1 * (1.0 - rho_norm ** 2)

        R = (self.R0 + shafranov_shift) + r * np.cos(theta + (self.delta * np.sin(theta)))
        Z = self.k * r * np.sin(theta)

        return R, Z

    def get_first_wall(self):
        """Gera o contorno da câmara de vácuo (parede)"""
        # A parede é um pouco maior que o plasma (rho = 1.1)
        return self.generate_surface(rho_norm=1.15)