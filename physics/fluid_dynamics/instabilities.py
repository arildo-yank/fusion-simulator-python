"""
Arquivo: physics/fluid_dynamics/instabilities.py
Descrição: Monitoramento de instabilidades MHD (Sawtooth, ELMs, Disrupções).
"""
import random


class InstabilityMonitor:
    def __init__(self):
        self.last_sawtooth = 0.0

    def check_events(self, time, q95, density_limit_ratio):
        """
        Verifica se ocorrem instabilidades baseadas nos parâmetros atuais.
        Retorna dicionário com status.
        """
        result = {
            "crash": False,
            "drop_T": 0.0,
            "drop_n": 0.0,
            "events": [],
            "reason": ""
        }

        # 1. Disrupção por q95 baixo (Kink Mode)
        if q95 < 2.0:
            # Probabilidade aumenta drasticamente abaixo de 2.0
            if random.random() < 0.1:
                result["crash"] = True
                result["reason"] = f"Low q95 ({q95:.2f})"
                return result

        # 2. Sawtooth Crash (Dente de Serra) - Periódico
        # Acontece quando q no centro < 1 (aprox a cada 1 seg)
        if (time - self.last_sawtooth) > 1.0:
            if random.random() < 0.5:  # 50% chance se tempo passou
                result["drop_T"] = 0.10  # Perde 10% da temperatura central
                result["events"].append("Sawtooth")
                self.last_sawtooth = time

        return result