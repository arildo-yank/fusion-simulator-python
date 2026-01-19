"""
Arquivo: ui/dashboard.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Painel Principal (Cockpit) v2.2.
           - Menu Operação: Presets de ignição e pouso.
           - Menu Ajuda: Guia de Segurança (Como não explodir).
           - Integração total com diagnósticos.
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QSlider, QCheckBox, QGroupBox,
                             QSplitter, QMenuBar, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QAction, QFont, QColor

from engine.simulation_loop import TokamakSimulator
from ui.widgets import (TelemetryPlot, ReactorWidget, PerformanceGauge, DataLoggerWidget)
from ui.control_panel import ScientificControlPanel
from ui.view_3d_advanced import TokamakGLWidget
from ui.breakeven_calculator import BreakevenCalculator
from ui.disruption_predictor import DisruptionPredictor


# --- JANELA DE DIAGNÓSTICOS ---
class FullDiagnosticsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Diagnósticos de Engenharia & Telemetria")
        self.resize(1100, 700)
        self.setStyleSheet("background-color: #080815; color: white;")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Parâmetro", "Valor Atual"])
        self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet("""
            QTableWidget { background-color: #12121e; gridline-color: #333; font-family: Consolas; font-size: 13px; }
            QHeaderView::section { background-color: #00aaff; color: black; font-weight: bold; }
            QTableWidget::item { padding: 5px; }
        """)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.params = [
            "Tempo de Simulação", "Temperatura Central (T_e)", "Densidade do Plasma (n_e)",
            "Corrente de Plasma (Ip)", "Campo Toroidal (Bt)", "Pressão Beta Toroidal",
            "Fator de Segurança (q95)", "Potência Auxiliar (Injetada)",
            "Potência de Fusão (Gerada)", "Ganho de Energia (Q)",
            "Perdas Térmicas (Estimadas)", "Status do Sistema"
        ]
        self.table.setRowCount(len(self.params))
        for i, p in enumerate(self.params):
            self.table.setItem(i, 0, QTableWidgetItem(p))
            self.table.setItem(i, 1, QTableWidgetItem("---"))

        layout.addWidget(self.table, stretch=1)

        right_panel = QWidget()
        r_layout = QVBoxLayout(right_panel)
        self.plot_beta = TelemetryPlot("Beta Toroidal (Estabilidade)", "%", "#ffaa00", y_range=(0, 0.06))
        self.plot_fus = TelemetryPlot("Potência de Fusão Gerada", "MW", "#ff33ff", y_range=(0, 500))
        self.plot_q = TelemetryPlot("Margem de Segurança (q95)", "", "#00ffaa", y_range=(0, 10))
        r_layout.addWidget(self.plot_beta);
        r_layout.addWidget(self.plot_fus);
        r_layout.addWidget(self.plot_q)
        layout.addWidget(right_panel, stretch=2)

    def update_data(self, state):
        p_fus_mw = state['Q_gain'] * state['P_aux_MW']
        beta_perc = state['beta_toroidal'] * 100
        values = [
            f"{state['time']:.2f} s", f"{state['T_keV']:.2f} keV", f"{state['density']:.2e} m⁻³",
            f"{state['plasma_current_MA']:.2f} MA", "5.3 T", f"{beta_perc:.3f} %",
            f"{state['q_95']:.2f}", f"{state['P_aux_MW']:.1f} MW", f"{p_fus_mw:.1f} MW",
            f"{state['Q_gain']:.2f}", f"{state['P_loss'] / 1e6:.1f} MW/m³", f"{state['status']}"
        ]
        for i, v in enumerate(values):
            self.table.item(i, 1).setText(v)
            if i == 11:
                color = QColor("#00ff00") if "STABLE" in v else QColor("#ff0000")
                self.table.item(i, 1).setForeground(color)
        self.plot_beta.update_data(state['beta_toroidal'])
        self.plot_fus.update_data(p_fus_mw)
        self.plot_q.update_data(state['q_95'])


# --- JANELA DO FEIJÃO ---
class BeanPlotWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Monitor de Perfil 2D (Poloidal)")
        self.resize(500, 700)
        self.setStyleSheet("background-color: #050510;")
        self.reactor_widget = ReactorWidget()
        self.setCentralWidget(self.reactor_widget)

    def update_data(self, T_keV, status):
        is_unstable = status != "STABLE"
        self.reactor_widget.update_plasma(T_keV, is_unstable)


# --- DASHBOARD PRINCIPAL ---
class MainDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FusionSim2 - Siliconera.ca")
        self.resize(1600, 1000)
        self.setStyleSheet("background-color: #0a0a1a; color: #e0e0e0;")

        self.sim = TokamakSimulator(t_max=9999, dt=0.02)

        self.window_2d_bean = None
        self.window_diag = None
        self.window_3d_pop = None
        self.calc_window = None
        self.pred_window = None

        self._init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(16)

    def _init_ui(self):
        self._create_menubar()

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ESQUERDA
        left_panel = QWidget()
        l_layout = QVBoxLayout(left_panel)
        l_layout.setContentsMargins(5, 5, 5, 5)

        self.sci_panel = ScientificControlPanel()
        self.sci_panel.params_changed.connect(self.sim.update_params)
        self.sci_panel.mode_changed.connect(self.sim.set_control_mode)
        l_layout.addWidget(self.sci_panel)

        gauges_lay = QHBoxLayout()
        try:
            self.gauge_q95 = PerformanceGauge("Fator q95", 0, 10, 3.0)
            self.gauge_beta = PerformanceGauge("Beta Toroidal", 0, 0.05, 0.03)
            gauges_lay.addWidget(self.gauge_q95);
            gauges_lay.addWidget(self.gauge_beta)
            l_layout.addLayout(gauges_lay)
        except:
            pass

        self.plot_temp = TelemetryPlot("Temperatura (keV)", "keV", "#ff3333", y_range=(0, 30))
        self.plot_dens = TelemetryPlot("Densidade (10^20)", "n", "#33ff33", y_range=(0, 2.0))
        self.plot_gain = TelemetryPlot("Ganho (Q)", "Gain", "#3333ff", y_range=(0, 20))
        l_layout.addWidget(self.plot_temp);
        l_layout.addWidget(self.plot_dens);
        l_layout.addWidget(self.plot_gain)

        # DIREITA
        right_panel = QWidget()
        r_layout = QVBoxLayout(right_panel)

        self.view3d = TokamakGLWidget()
        r_layout.addWidget(self.view3d, stretch=3)

        vis_ctrl = QHBoxLayout()
        vis_ctrl.addWidget(QLabel("Velocidade Simulação:"))
        self.sld_speed = QSlider(Qt.Orientation.Horizontal)
        self.sld_speed.setRange(0, 200);
        self.sld_speed.setValue(100)
        self.sld_speed.valueChanged.connect(self.view3d.set_simulation_speed)
        vis_ctrl.addWidget(self.sld_speed)

        self.chk_cut = QCheckBox("Corte (Cutaway)")
        self.chk_cut.setStyleSheet("color: #00aaff; font-weight: bold;")
        self.chk_cut.toggled.connect(self.view3d.set_cutaway)
        vis_ctrl.addWidget(self.chk_cut)
        r_layout.addLayout(vis_ctrl)

        try:
            self.logger = DataLoggerWidget()
            r_layout.addWidget(self.logger, stretch=1)
        except:
            pass

        splitter.addWidget(left_panel);
        splitter.addWidget(right_panel)
        splitter.setSizes([600, 1000])
        main_layout.addWidget(splitter)

    def _create_menubar(self):
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar { background-color: #1a1a2e; color: white; font-size: 14px; font-weight: bold; }
            QMenuBar::item:selected { background-color: #00aaff; color: black; }
            QMenu { background-color: #1a1a2e; border: 1px solid #555; }
            QMenu::item::selected { background-color: #00aaff; color: black; }
        """)

        # 1. ARQUIVO
        file_menu = menubar.addMenu("Arquivo")
        file_menu.addAction("Sair", self.close)

        # 2. OPERAÇÃO (NOVO - PRESETS)
        op_menu = menubar.addMenu("Operação")

        act_startup = QAction("🟢 Modo Startup (Seguro)", self)
        act_startup.triggered.connect(lambda: self.apply_preset('startup'))
        op_menu.addAction(act_startup)

        act_ignition = QAction("🚀 Tentar Ignição (Alta Potência)", self)
        act_ignition.triggered.connect(lambda: self.apply_preset('ignition'))
        op_menu.addAction(act_ignition)

        act_shutdown = QAction("🔴 Desligamento de Emergência", self)
        act_shutdown.triggered.connect(lambda: self.apply_preset('shutdown'))
        op_menu.addAction(act_shutdown)

        # 3. VISUALIZAÇÃO
        view_menu = menubar.addMenu("Visualização")

        act_bean = QAction("📐 Monitor 2D (Corte Transversal)", self)
        act_bean.setShortcut("Ctrl+2")
        act_bean.triggered.connect(self.open_2d_bean_window)
        view_menu.addAction(act_bean)

        act_diag = QAction("📊 Diagnósticos Completos (Tabela + Gráficos)", self)
        act_diag.setShortcut("Ctrl+D")
        act_diag.triggered.connect(self.open_diagnostics_window)
        view_menu.addAction(act_diag)

        view_menu.addAction("🌀 Janela 3D Separada", self.open_3d_popup)

        # 4. FERRAMENTAS
        tools_menu = menubar.addMenu("Ferramentas")
        tools_menu.addAction("Calculadora Breakeven", self.open_calculator)
        tools_menu.addAction("Preditor de Disrupção (IA)", self.open_predictor)

        # 5. AJUDA (NOVO - DICAS)
        help_menu = menubar.addMenu("Ajuda")
        act_tips = QAction("📖 Guia de Segurança (Como não explodir)", self)
        act_tips.triggered.connect(self.show_safety_guide)
        help_menu.addAction(act_tips)

    # --- LÓGICA DE OPERAÇÃO ---
    def apply_preset(self, mode):
        """Aplica configurações físicas direto no motor"""
        params = {}
        if mode == 'startup':
            params = {'B_t': 5.3, 'I_p': 12.0, 'n_target': 1.0, 'P_manual': 0.0}
            self.sim.set_control_mode(False)  # PID Automático

        elif mode == 'ignition':
            # Configuração agressiva para fusão
            params = {'B_t': 8.0, 'I_p': 18.0, 'n_target': 1.5, 'P_manual': 80.0}
            self.sim.set_control_mode(True)  # Manual Override

        elif mode == 'shutdown':
            params = {'P_manual': 0.0, 'n_target': 0.0}
            self.sim.set_control_mode(True)  # Corta potência

        self.sim.update_params(params)
        # Aviso visual
        QMessageBox.information(self, "Comando Enviado", f"Configuração '{mode.upper()}' aplicada ao reator.")

    def show_safety_guide(self):
        """Pop-up com dicas vitais"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Protocolos de Segurança - Tokamak")
        msg.setStyleSheet("background-color: #1a1a2e; color: white;")
        msg.setText(
            "<h3>⚠️ GUI DE PREVENÇÃO DE DISRUPÇÕES</h3>"
            "<p>Siga estas regras para evitar que o plasma colapse:</p>"
            "<ul>"
            "<li><b>Mantenha q95 > 2.0:</b> Se o Fator de Segurança cair abaixo de 2, o plasma torce e explode (Kink Mode). "
            "<i>Solução: Aumente o Campo Toroidal (Bt) ou reduza a Corrente (Ip).</i></li>"
            "<br>"
            "<li><b>Limite de Greenwald:</b> Não coloque densidade demais se a corrente for baixa. "
            "<i>Solução: Se quiser n > 1.5, suba a corrente para 15MA+.</i></li>"
            "<br>"
            "<li><b>Limite Beta (Troyon):</b> Muita pressão magnética causa instabilidade de balão. "
            "<i>Solução: Se o Beta passar de 3%, aumente o campo magnético (Bt).</i></li>"
            "</ul>"
            "<p><b>Para Ignição (Q > 1):</b> Você precisa de Temperatura > 15 keV. Use o modo 'Tentar Ignição' no menu Operação.</p>"
        )
        msg.exec()

    # --- JANELAS ---
    def open_2d_bean_window(self):
        if self.window_2d_bean is None: self.window_2d_bean = BeanPlotWindow()
        self.window_2d_bean.show();
        self.window_2d_bean.raise_();
        self.window_2d_bean.activateWindow()

    def open_diagnostics_window(self):
        if self.window_diag is None: self.window_diag = FullDiagnosticsWindow()
        self.window_diag.show();
        self.window_diag.raise_();
        self.window_diag.activateWindow()

    def open_3d_popup(self):
        if self.window_3d_pop is None:
            self.window_3d_pop = TokamakGLWidget()
            self.window_3d_pop.resize(1000, 800)
        self.window_3d_pop.show()

    def open_calculator(self):
        if self.calc_window is None: self.calc_window = BreakevenCalculator()
        self.calc_window.show()

    def open_predictor(self):
        if self.pred_window is None: self.pred_window = DisruptionPredictor()
        self.pred_window.show()

    def update_loop(self):
        state = self.sim.step()
        self.plot_temp.update_data(state['T_keV'])
        self.plot_dens.update_data(state['density'] / 1e20)
        self.plot_gain.update_data(state['Q_gain'])

        if hasattr(self, 'gauge_q95'):
            self.gauge_q95.set_value(state['q_95'])
            self.gauge_beta.set_value(state['beta_toroidal'])

        if hasattr(self, 'logger'): self.logger.add_entry(state)
        if self.view3d.isVisible(): self.view3d.set_plasma_state(state['T_keV'], state['density'])

        if self.window_2d_bean and self.window_2d_bean.isVisible():
            self.window_2d_bean.update_data(state['T_keV'], state['status'])
        if self.window_diag and self.window_diag.isVisible():
            self.window_diag.update_data(state)
        if self.window_3d_pop and self.window_3d_pop.isVisible():
            self.window_3d_pop.set_plasma_state(state['T_keV'], state['density'])