"""
Arquivo: engine/simulation_loop.py
Autor: Arildo Yank
Descrição: Motor principal de tempo (Versão Blindada).
           Integra Termodinâmica, Controle e Física com proteções anti-crash.
"""
import numpy as np
from physics.thermodynamics.energy_balance import calculate_energy_derivative
from physics.fluid_dynamics.transport_coeffs import calculate_confinement_time
from physics.nuclear.reaction_rates import FusionReactor
from physics.electromagnetics.magnetic_fields import MagneticFieldProfile
from physics.fluid_dynamics.instabilities import InstabilityMonitor
from control.pid import PIDController
from config.constants import e
from config.reactor_specs import ReactorSpecs


class TokamakSimulator:
    def __init__(self, t_max=10.0, dt=0.01):
        self.t_max = t_max
        self.dt = dt
        self.time = 0.0
        self.history = []

        # Specs e Subsistemas
        self.specs = ReactorSpecs()
        self.reactor_calc = FusionReactor(self.specs.Volume)
        self.magnetics = MagneticFieldProfile(self.specs.R_major, self.specs.a_minor)
        self.instability_monitor = InstabilityMonitor()

        # Estado Inicial Seguro
        self.n_target = 1.0e20
        self.n = self.n_target
        self.T_keV = 4.0  # Começa quente para facilitar ignição
        self.P_aux_MW = 50.0

        # Controle
        self.manual_mode = False
        self.manual_P_aux = 0.0
        self.temp_controller = PIDController(Kp=5.0, Ki=2.0, Kd=0.1, setpoint=20.0, output_limits=(0.0, 100.0))

    def set_control_mode(self, manual: bool):
        self.manual_mode = manual

    def update_params(self, params):
        if 'B_t' in params: self.specs.B_toroidal = params['B_t']
        if 'I_p' in params: self.specs.I_plasma = params['I_p'] * 1e6
        if 'n_target' in params: self.n_target = params['n_target'] * 1e20
        if 'P_manual' in params: self.manual_P_aux = params['P_manual']

    def step(self):
        # 1. Controle
        if self.manual_mode:
            self.P_aux_MW = self.manual_P_aux
        else:
            self.P_aux_MW = self.temp_controller.update(self.T_keV, self.dt)

        # 2. Magnética (q95)
        Bp_edge = self.magnetics.get_poloidal_field(self.specs.a_minor, self.specs.I_plasma)
        if Bp_edge == 0: Bp_edge = 0.001  # Proteção div/0

        q_factor = (self.specs.a_minor * self.specs.B_toroidal) / (self.specs.R_major * Bp_edge)
        q_factor = q_factor * ((1 + self.specs.elongation ** 2) / 2)

        status = "STABLE"
        if q_factor < 2.0: status = "DISRUPTION WARNING"

        # 3. Instabilidades
        instability = self.instability_monitor.check_events(self.time, q_factor, 2.0)

        if instability["crash"]:
            self.T_keV = 0.1  # Reseta para estado frio, não zero
            self.n = self.n * 0.1
            status = "DISRUPTED"
        else:
            self.T_keV *= (1.0 - instability["drop_T"])
            self.n *= (1.0 - instability["drop_n"])

        # 4. Confinamento (tau_E)
        P_loss_est = max(1.0, self.P_aux_MW)  # Estimativa mínima
        tau_E = calculate_confinement_time(
            1.0, self.specs.I_plasma / 1e6, self.specs.B_toroidal, self.n / 1e19, P_loss_est,
            self.specs.R_major, self.specs.epsilon, self.specs.elongation
        )
        tau_E = max(0.05, min(tau_E, 10.0))  # Limites físicos razoáveis

        # 5. Balanço de Energia (Termodinâmica)
        P_aux_dens = (self.P_aux_MW * 1e6) / self.specs.Volume

        dW_dt, P_fus_dens, P_loss_dens = calculate_energy_derivative(
            self.n, self.T_keV, P_aux_dens, tau_E
        )

        # Atualiza Temperatura (dT = dW / 3nk)
        heat_cap = 3.0 * self.n * (1000.0 * e)
        if heat_cap > 0:
            dT_dt = dW_dt / heat_cap
            self.T_keV += dT_dt * self.dt

        # --- TRAVAS DE SEGURANÇA (CLAMPING) ---
        # Impede números negativos ou infinitos que quebram o gráfico
        self.T_keV = max(0.1, min(self.T_keV, 100.0))  # Min 100eV, Max 100keV
        self.n = max(1e18, min(self.n, 1e22))  # Densidade mínima e máxima

        # 6. Combustível
        fuel_error = self.n_target - self.n
        self.n += fuel_error * 0.1 * self.dt  # Controle proporcional simples

        self.time += self.dt

        # Output
        state = {
            "time": self.time,
            "T_keV": self.T_keV,
            "density": self.n,
            "q_95": q_factor,
            "status": status,
            "P_aux_MW": self.P_aux_MW,
            "Q_gain": P_fus_dens / (P_aux_dens + 1e-3),
            "P_loss": P_loss_dens,
            "plasma_current_MA": self.specs.I_plasma / 1e6,
            "beta_toroidal": 0.02 * (self.T_keV / 10) * (self.n / 1e20) / (self.specs.B_toroidal ** 2)  # Aprox simples
        }
        self.history.append(state)
        return state

    def run(self):
        steps = int(self.t_max / self.dt)
        for i in range(steps):
            self.step()
        return self.history