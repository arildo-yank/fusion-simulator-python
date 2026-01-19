"""
Arquivo: main.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Ponto de entrada do FusionSim2. Executa a simulação temporal e
           gera o painel de telemetria completo (Termodinâmica + Magnética).
"""
import sys
import os
import matplotlib.pyplot as plt

# Adiciona diretório atual ao path para garantir imports
sys.path.append(os.getcwd())

from engine.simulation_loop import TokamakSimulator


def main():
    print("⚡ Inicializando FusionSim2 (Configuração ITER-Like)...")

    # 1. Configurar Simulação
    # Vamos rodar por 5 segundos para ver a estabilização
    sim = TokamakSimulator(t_max=5.0, dt=0.01)

    # 2. Rodar
    data = sim.run()

    # 3. Extrair Dados para Plotagem
    tempos = [d['time'] for d in data]
    temps = [d['T_keV'] for d in data]
    qs = [d['Q_gain'] for d in data]
    q95s = [d['q_95'] for d in data]
    p_aux = [d['P_aux_MW'] for d in data]

    try:
        # Configurar Painel de 3 Gráficos
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 12), sharex=True)
        plt.subplots_adjust(hspace=0.3)
        fig.suptitle(f"Telemetria FusionSim2 - Autor: Arildo Yank", fontsize=16)

        # --- GRÁFICO 1: Termodinâmica e Controle ---
        color = 'tab:red'
        ax1.set_ylabel('Temp Plasma (keV)', color=color, fontsize=10)
        ax1.plot(tempos, temps, color=color, linewidth=2, label='Temperatura')
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.grid(True, alpha=0.3)

        # Eixo secundário para mostrar o PID trabalhando (Potência Auxiliar)
        ax1b = ax1.twinx()
        color = 'tab:orange'
        ax1b.set_ylabel('Aquecimento Auxiliar (MW)', color=color, fontsize=10)
        ax1b.plot(tempos, p_aux, color=color, linestyle='--', alpha=0.6, label='P_aux (PID)')
        ax1b.tick_params(axis='y', labelcolor=color)
        ax1.set_title("Controle Térmico (PID)", fontsize=12)

        # --- GRÁFICO 2: Eficiência (Fator Q) ---
        color = 'tab:blue'
        ax2.set_ylabel('Fator Q (Ganho)', color=color, fontsize=10)
        ax2.plot(tempos, qs, color=color, linewidth=2)
        ax2.tick_params(axis='y', labelcolor=color)
        ax2.grid(True, alpha=0.3)

        # Linhas de referência
        ax2.axhline(y=10.0, color='purple', linestyle=':', label='Q=10 (Comercial)')
        ax2.axhline(y=5.0, color='green', linestyle=':', label='Q=5 (Ignição)')
        ax2.axhline(y=1.0, color='gray', linestyle=':', label='Q=1 (Breakeven)')
        ax2.legend(loc='lower right')
        ax2.set_title("Eficiência de Fusão", fontsize=12)

        # --- GRÁFICO 3: Estabilidade Magnética (Novo!) ---
        color = 'tab:purple'
        ax3.set_xlabel('Tempo (s)', fontsize=12)
        ax3.set_ylabel('Fator de Segurança (q95)', color=color, fontsize=10)
        ax3.plot(tempos, q95s, color=color, linewidth=2)
        ax3.tick_params(axis='y', labelcolor=color)
        ax3.grid(True, alpha=0.3)

        # Zona de Perigo (Disrupção)
        ax3.axhline(y=3.0, color='green', linestyle='--', label='Meta Operacional (q=3)')
        ax3.axhline(y=2.0, color='red', linewidth=2, linestyle='-', label='LIMITE DE DISRUPÇÃO (q=2)')
        ax3.fill_between(tempos, 0, 2.0, color='red', alpha=0.1)  # Pinta a zona de perigo
        ax3.legend(loc='upper right')
        ax3.set_title("Estabilidade Magnetohidrodinâmica (MHD)", fontsize=12)

        # Ajustar limites do q95 para ficar bonito
        ax3.set_ylim(0, max(max(q95s) + 1, 5))

        print("📊 Gerando painel de controle...")
        plt.show()

    except Exception as e:
        print(f"⚠️ Erro ao gerar gráfico: {e}")
        print("Verifique se o 'matplotlib' está instalado.")


if __name__ == "__main__":
    main()