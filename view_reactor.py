"""
Arquivo: view_reactor.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Visualizador de geometria do reator.
           Plota as superfícies de fluxo magnético (Equilíbrio MHD).
"""
import sys
import os
import matplotlib.pyplot as plt
import numpy as np

sys.path.append(os.getcwd())

from config.reactor_specs import ReactorSpecs
from physics.electromagnetics.flux_surfaces import FluxSurfaceCalculator


def plot_cross_section():
    specs = ReactorSpecs()
    calc = FluxSurfaceCalculator(specs)

    plt.figure(figsize=(10, 10))

    # 1. Desenhar a Primeira Parede (Câmara de Vácuo)
    Rw, Zw = calc.get_first_wall()
    plt.plot(Rw, Zw, color='black', linewidth=3, label='Primeira Parede (Tungstênio)')
    plt.fill(Rw, Zw, color='gray', alpha=0.1)  # Fundo cinza claro

    # 2. Desenhar as Superfícies de Fluxo (O Plasma)
    # Desenhamos várias camadas (onion rings) do centro (0) até a borda (1)
    rhos = np.linspace(0.1, 1.0, 10)

    # Mapa de cores para temperatura (Centro quente = Amarelo, Borda fria = Vermelho)
    cmap = plt.get_cmap('autumn_r')

    print(f"📐 Gerando geometria do Tokamak (R0={specs.R_major}m, a={specs.a_minor}m)...")

    for rho in rhos:
        R, Z = calc.generate_surface(rho)
        color = cmap(rho)  # Cor baseada no raio

        # A borda (rho=1.0) é a Separatrix (última linha fechada)
        style = '-' if rho < 0.99 else '--'
        width = 1 if rho < 0.99 else 2
        label = 'Separatrix' if rho >= 0.99 else None

        plt.plot(R, Z, color=color, linestyle=style, linewidth=width, label=label)

    # 3. Desenhar o Eixo Central
    plt.plot(specs.R_major, 0, 'rx', markersize=10, label='Eixo Magnético')

    # Decoração
    plt.title(f"Seção Transversal do Plasma - {specs.I_plasma / 1e6:.1f} MA", fontsize=14)
    plt.xlabel("Raio Maior R (m)")
    plt.ylabel("Altura Z (m)")
    plt.axis('equal')  # Importante para não distorcer o círculo
    plt.grid(True, alpha=0.3, linestyle=':')
    plt.legend(loc='upper right')

    print("✅ Plot gerado.")
    plt.show()


if __name__ == "__main__":
    plot_cross_section()