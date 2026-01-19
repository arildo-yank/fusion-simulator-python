"""
Arquivo: debug_physics.py
Descrição: Teste de Integridade do Sistema (Smoke Test).
           Verifica constantes, importações e o ciclo de simulação.
"""
import sys
import os
import numpy as np

# Adiciona diretório atual ao path
sys.path.append(os.getcwd())


def print_status(component, status, message=""):
    icon = "✅" if status else "❌"
    print(f"{icon} [{component}] {message}")


def test_constants():
    print("\n--- 1. VERIFICAÇÃO DE CONSTANTES ---")
    try:
        from config import constants

        required = ['e', 'm_e', 'c', 'h', 'k_B', 'epsilon_0', 'mu_0']
        missing = [c for c in required if not hasattr(constants, c)]

        if missing:
            print_status("Constantes", False, f"Faltando: {missing}")
            return False

        print_status("Constantes", True, "Todas as constantes fundamentais presentes.")
        return True
    except ImportError as e:
        print_status("Constantes", False, f"Erro de importação: {e}")
        return False


def test_physics_modules():
    print("\n--- 2. TESTE UNITÁRIO DE FÍSICA ---")
    try:
        # Teste 1: Bremsstrahlung
        from physics.thermodynamics.bremsstrahlung import calculate_bremsstrahlung_loss
        p_brem = calculate_bremsstrahlung_loss(1e20, 10.0)  # n=1e20, T=10keV
        if p_brem > 0:
            print_status("Bremsstrahlung", True, f"Perda calculada: {p_brem:.2e} W/m3")
        else:
            print_status("Bremsstrahlung", False, "Retornou zero ou negativo!")

        # Teste 2: Taxa de Reação
        from physics.nuclear.reaction_rates import FusionReactor
        reactor = FusionReactor(volume=100)
        rate = reactor.calculate_reaction_rate(0.5e20, 0.5e20, 10.0)  # T=10keV
        if rate > 0:
            print_status("Nuclear Rates", True, f"Taxa de reação: {rate:.2e} fusões/s/m3")
        else:
            print_status("Nuclear Rates", False, "Reação nuclear zerada (Verifique fórmula Hively)")

        # Teste 3: Balanço de Energia (Integração)
        from physics.thermodynamics.energy_balance import calculate_energy_derivative
        # P_aux = 1MW/m3, tau=2s
        dw, p_alpha, p_loss = calculate_energy_derivative(1e20, 10.0, 1e6, 2.0)
        print_status("Energy Balance", True, f"Alpha: {p_alpha / 1e6:.2f} MW/m3 | Perda: {p_loss / 1e6:.2f} MW/m3")

        return True
    except Exception as e:
        print_status("Física", False, f"Crash durante cálculo: {e}")
        return False


def test_simulation_loop():
    print("\n--- 3. TESTE DE INTEGRAÇÃO (MOTOR) ---")
    try:
        from engine.simulation_loop import TokamakSimulator

        sim = TokamakSimulator(t_max=0.1, dt=0.01)
        print_status("Inicialização", True, "TokamakSimulator instanciado.")

        # Tenta dar 1 passo
        state = sim.step()

        # Valida dados de saída
        if state['T_keV'] > 0 and state['density'] > 0:
            print_status("Ciclo de Simulação", True, f"Passo concluído. T={state['T_keV']:.2f} keV")
        else:
            print_status("Ciclo de Simulação", False, "Estado inválido (Zero ou Negativo)")

        return True
    except Exception as e:
        print_status("Motor", False, f"CRITICAL FAILURE: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("==========================================")
    print("   DIAGNÓSTICO DE SISTEMA FUSIONSIM2")
    print("==========================================")

    if test_constants() and test_physics_modules() and test_simulation_loop():
        print("\n✅ \033[92mSISTEMA OPERACIONAL. PODE RODAR O GUI.\033[0m")
    else:
        print("\n❌ \033[91mFALHA NO DIAGNÓSTICO. CORRIJA OS ERROS ACIMA.\033[0m")