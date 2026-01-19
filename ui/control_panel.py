"""
Arquivo: ui/control_panel.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Painel de Controle Científico. Permite ajuste fino dos parâmetros
           físicos do Tokamak em tempo real.

Melhorias implementadas:
1. Organização por abas para melhor navegação
2. Adição de mais parâmetros físicos
3. Indicadores de status e limites seguros
4. Layout responsivo com grupos expandíveis
5. Sistema de presets para configurações comuns
6. Feedback visual dos valores alterados
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QFormLayout, QTabWidget,
    QDoubleSpinBox, QSlider, QCheckBox, QLabel, QPushButton,
    QHBoxLayout, QFrame, QGridLayout, QComboBox, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class ScientificControlPanel(QWidget):
    """Painel de controle científico para simulação de Tokamak"""

    # Sinais
    params_changed = pyqtSignal(dict)
    mode_changed = pyqtSignal(bool)
    preset_loaded = pyqtSignal(str)

    # Cores para diferentes grupos
    COLORS = {
        'magnetic': '#00aaff',  # Azul para campos magnéticos
        'plasma': '#ff3333',  # Vermelho para parâmetros de plasma
        'fuel': '#33ff33',  # Verde para combustível
        'heating': '#ffaa00',  # Laranja para aquecimento
        'diagnostics': '#aa33ff',  # Roxo para diagnósticos
        'safety': '#ff3366'  # Rosa para limites de segurança
    }

    # Valores padrão (substituir pelas constantes reais quando disponíveis)
    DEFAULT_VALUES = {
        'B_T': 5.3,  # Campo Toroidal (T)
        'I_P': 12.0,  # Corrente de Plasma (MA)
        'N_E': 1.0,  # Densidade de elétrons (10²⁰ m⁻³)
        'B_T_MAX': 15.0,  # Campo Toroidal máximo (T)
        'I_P_MAX': 30.0,  # Corrente de Plasma máximo (MA)
        'BETA_MAX': 0.10,  # Beta máximo (10%)
        'MAJOR_RADIUS': 1.8,  # Raio maior (m)
        'MINOR_RADIUS': 0.5,  # Raio menor (m)
    }

    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.setup_presets()
        self.last_values = {}

    def setup_ui(self):
        """Configura a interface do usuário"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Cabeçalho
        header = QLabel("Painel de Controle Científico - Tokamak")
        header_font = QFont()
        header_font.setPointSize(12)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setStyleSheet("color: #ffffff; padding: 5px;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header)

        # Widget de abas para organização
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #555; background-color: #222; }
            QTabBar::tab { background-color: #333; color: #aaa; padding: 8px 16px; }
            QTabBar::tab:selected { background-color: #444; color: #fff; }
            QTabBar::tab:hover { background-color: #3a3a3a; }
        """)

        # Adiciona as abas
        self.tab_widget.addTab(self.create_magnetic_tab(), "Magnético")
        self.tab_widget.addTab(self.create_plasma_tab(), "Plasma")
        self.tab_widget.addTab(self.create_heating_tab(), "Aquecimento")
        self.tab_widget.addTab(self.create_diagnostics_tab(), "Diagnósticos")

        main_layout.addWidget(self.tab_widget)

        # Seção de presets
        main_layout.addWidget(self.create_presets_section())

        # Barra de status
        self.status_label = QLabel("✅ Sistema pronto")
        self.status_label.setStyleSheet("color: #33ff33; padding: 5px; background-color: #2a2a2a;")
        main_layout.addWidget(self.status_label)

        main_layout.addStretch()

    def create_magnetic_tab(self):
        """Cria a aba de controle magnético"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Grupo: Confinamento Magnético
        mag_group = self.create_styled_groupbox(
            "Confinamento Magnético", self.COLORS['magnetic']
        )
        mag_layout = QGridLayout()

        # Campo Toroidal (B_t)
        row = 0
        mag_layout.addWidget(QLabel("Campo Toroidal (T):"), row, 0)
        self.spin_bt = self._make_spinbox(self.DEFAULT_VALUES['B_T'], 0.1, self.DEFAULT_VALUES['B_T_MAX'], 0.1)
        mag_layout.addWidget(self.spin_bt, row, 1)
        mag_layout.addWidget(self._make_value_label(f"{self.DEFAULT_VALUES['B_T_MAX']} T (max)"), row, 2)

        # Corrente de Plasma (I_p)
        row += 1
        mag_layout.addWidget(QLabel("Corrente Plasma (MA):"), row, 0)
        self.spin_ip = self._make_spinbox(self.DEFAULT_VALUES['I_P'], 0.1, self.DEFAULT_VALUES['I_P_MAX'], 0.5)
        mag_layout.addWidget(self.spin_ip, row, 1)
        mag_layout.addWidget(self._make_value_label(f"{self.DEFAULT_VALUES['I_P_MAX']} MA (max)"), row, 2)

        # Campo Poloidal
        row += 1
        mag_layout.addWidget(QLabel("Campo Poloidal (T):"), row, 0)
        self.spin_bp = self._make_spinbox(0.5, 0.01, 5.0, 0.05)
        mag_layout.addWidget(self.spin_bp, row, 1)

        # Fator de Segurança (q)
        row += 1
        mag_layout.addWidget(QLabel("Fator de Segurança (q):"), row, 0)
        self.spin_q = self._make_spinbox(3.0, 2.0, 10.0, 0.1)
        mag_layout.addWidget(self.spin_q, row, 1)
        mag_layout.addWidget(self._make_value_label(">2.0 para estabilidade"), row, 2)

        mag_group.setLayout(mag_layout)
        layout.addWidget(mag_group)

        # Grupo: Geometria
        geo_group = self.create_styled_groupbox(
            "Geometria do Tokamak", self.COLORS['magnetic']
        )
        geo_layout = QFormLayout()

        # Raio Maior
        self.spin_major_radius = self._make_spinbox(self.DEFAULT_VALUES['MAJOR_RADIUS'], 1.0, 10.0, 0.1)
        geo_layout.addRow("Raio Maior (m):", self.spin_major_radius)

        # Raio Menor
        self.spin_minor_radius = self._make_spinbox(self.DEFAULT_VALUES['MINOR_RADIUS'], 0.1, 3.0, 0.05)
        geo_layout.addRow("Raio Menor (m):", self.spin_minor_radius)

        # Aspect Ratio
        aspect = self.DEFAULT_VALUES['MAJOR_RADIUS'] / self.DEFAULT_VALUES['MINOR_RADIUS']
        self.lbl_aspect_ratio = QLabel(f"{aspect:.2f}")
        self.lbl_aspect_ratio.setStyleSheet("color: #aaa;")
        geo_layout.addRow("Aspect Ratio:", self.lbl_aspect_ratio)

        geo_group.setLayout(geo_layout)
        layout.addWidget(geo_group)

        layout.addStretch()
        return tab

    def create_plasma_tab(self):
        """Cria a aba de controle de plasma"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Grupo: Parâmetros do Plasma
        plasma_group = self.create_styled_groupbox(
            "Parâmetros do Plasma", self.COLORS['plasma']
        )
        plasma_layout = QGridLayout()

        # Densidade
        row = 0
        plasma_layout.addWidget(QLabel("Densidade (10²⁰ m⁻³):"), row, 0)
        self.spin_density = self._make_spinbox(self.DEFAULT_VALUES['N_E'], 0.1, 10.0, 0.1)
        plasma_layout.addWidget(self.spin_density, row, 1)
        plasma_layout.addWidget(self._make_value_label("Alvo: 1.0"), row, 2)

        # Temperatura
        row += 1
        plasma_layout.addWidget(QLabel("Temperatura (keV):"), row, 0)
        self.spin_temperature = self._make_spinbox(10.0, 1.0, 50.0, 1.0)
        plasma_layout.addWidget(self.spin_temperature, row, 1)

        # Pressão Beta
        row += 1
        plasma_layout.addWidget(QLabel("Pressão Beta (%):"), row, 0)
        self.spin_beta = self._make_spinbox(2.0, 0.1, self.DEFAULT_VALUES['BETA_MAX'] * 100, 0.1)
        plasma_layout.addWidget(self.spin_beta, row, 1)
        plasma_layout.addWidget(self._make_value_label(f"{self.DEFAULT_VALUES['BETA_MAX'] * 100:.1f}% (limite)"), row,
                                2)

        # Tempo de Confinamento
        row += 1
        plasma_layout.addWidget(QLabel("τ Confinamento (s):"), row, 0)
        self.spin_confinement = self._make_spinbox(1.0, 0.1, 10.0, 0.1)
        plasma_layout.addWidget(self.spin_confinement, row, 1)

        plasma_group.setLayout(plasma_layout)
        layout.addWidget(plasma_group)

        # Grupo: Combustível
        fuel_group = self.create_styled_groupbox(
            "Combustível", self.COLORS['fuel']
        )
        fuel_layout = QFormLayout()

        # Razão D:T
        self.combo_fuel_ratio = QComboBox()
        self.combo_fuel_ratio.addItems(["50:50", "70:30", "90:10", "Customizado"])
        self.combo_fuel_ratio.setStyleSheet("""
            QComboBox {
                background-color: #333;
                color: white;
                padding: 5px;
                border: 1px solid #555;
            }
            QComboBox::drop-down {
                border: none;
            }
        """)
        fuel_layout.addRow("Razão Deutério:Trítio:", self.combo_fuel_ratio)

        # Taxa de Injeção
        self.spin_fuel_rate = self._make_spinbox(1.0, 0.1, 10.0, 0.1)
        fuel_layout.addRow("Taxa de Injeção (g/s):", self.spin_fuel_rate)

        fuel_group.setLayout(fuel_layout)
        layout.addWidget(fuel_group)

        layout.addStretch()
        return tab

    def create_heating_tab(self):
        """Cria a aba de sistemas de aquecimento"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Grupo: Modo de Operação
        mode_group = self.create_styled_groupbox(
            "Modo de Operação", self.COLORS['heating']
        )
        mode_layout = QFormLayout()

        self.chk_manual = QCheckBox("Controle Manual (Override PID)")
        self.chk_manual.setStyleSheet("color: white; padding: 5px;")
        self.chk_manual.toggled.connect(self.on_mode_toggle)
        mode_layout.addRow(self.chk_manual)

        # Seletor de modo
        self.combo_heating_mode = QComboBox()
        self.combo_heating_mode.addItems(["PID Automático", "Manual", "Pulsado", "Rampa"])
        self.combo_heating_mode.currentTextChanged.connect(self.on_heating_mode_changed)
        self.combo_heating_mode.setStyleSheet("""
            QComboBox {
                background-color: #333;
                color: white;
                padding: 5px;
                border: 1px solid #555;
            }
        """)
        mode_layout.addRow("Modo de Aquecimento:", self.combo_heating_mode)

        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)

        # Grupo: Potência de Aquecimento
        power_group = self.create_styled_groupbox(
            "Potência de Aquecimento", self.COLORS['heating']
        )
        power_layout = QVBoxLayout()

        # NBI
        nbi_layout = QHBoxLayout()
        nbi_layout.addWidget(QLabel("NBI:"))
        self.slider_nbi = QSlider(Qt.Orientation.Horizontal)
        self.slider_nbi.setRange(0, 50)  # MW
        self.slider_nbi.setValue(0)
        self.slider_nbi.valueChanged.connect(self.on_param_change)
        self.lbl_nbi = QLabel("0 MW")
        self.lbl_nbi.setStyleSheet("color: white;")
        nbi_layout.addWidget(self.slider_nbi)
        nbi_layout.addWidget(self.lbl_nbi)
        power_layout.addLayout(nbi_layout)

        # ECRH
        ecrh_layout = QHBoxLayout()
        ecrh_layout.addWidget(QLabel("ECRH:"))
        self.slider_ecrh = QSlider(Qt.Orientation.Horizontal)
        self.slider_ecrh.setRange(0, 30)  # MW
        self.slider_ecrh.setValue(0)
        self.slider_ecrh.valueChanged.connect(self.on_param_change)
        self.lbl_ecrh = QLabel("0 MW")
        self.lbl_ecrh.setStyleSheet("color: white;")
        ecrh_layout.addWidget(self.slider_ecrh)
        ecrh_layout.addWidget(self.lbl_ecrh)
        power_layout.addLayout(ecrh_layout)

        # ICRH
        icrh_layout = QHBoxLayout()
        icrh_layout.addWidget(QLabel("ICRH:"))
        self.slider_icrh = QSlider(Qt.Orientation.Horizontal)
        self.slider_icrh.setRange(0, 20)  # MW
        self.slider_icrh.setValue(0)
        self.slider_icrh.valueChanged.connect(self.on_param_change)
        self.lbl_icrh = QLabel("0 MW")
        self.lbl_icrh.setStyleSheet("color: white;")
        icrh_layout.addWidget(self.slider_icrh)
        icrh_layout.addWidget(self.lbl_icrh)
        power_layout.addLayout(icrh_layout)

        # Potência Total
        self.lbl_total_power = QLabel("Total: 0 MW")
        self.lbl_total_power.setStyleSheet("font-weight: bold; color: #ffaa00;")
        power_layout.addWidget(self.lbl_total_power)

        power_group.setLayout(power_layout)
        layout.addWidget(power_group)

        layout.addStretch()
        return tab

    def create_diagnostics_tab(self):
        """Cria a aba de diagnósticos"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Grupo: Monitores
        diag_group = self.create_styled_groupbox(
            "Monitores em Tempo Real", self.COLORS['diagnostics']
        )
        diag_layout = QFormLayout()

        # Labels para valores monitorados
        self.lbl_q_value = QLabel("3.0")
        self.lbl_q_value.setStyleSheet("color: #33ff33; font-weight: bold;")
        diag_layout.addRow("Fator de Segurança (q):", self.lbl_q_value)

        self.lbl_beta_value = QLabel("2.0%")
        self.lbl_beta_value.setStyleSheet("color: #33ff33; font-weight: bold;")
        diag_layout.addRow("Pressão Beta:", self.lbl_beta_value)

        self.lbl_greenwald = QLabel("1.0")
        self.lbl_greenwald.setStyleSheet("color: #33ff33; font-weight: bold;")
        diag_layout.addRow("Limite Greenwald:", self.lbl_greenwald)

        self.lbl_triple_product = QLabel("1.0e21")
        self.lbl_triple_product.setStyleSheet("color: #33ff33; font-weight: bold;")
        diag_layout.addRow("Produto Triplo:", self.lbl_triple_product)

        diag_group.setLayout(diag_layout)
        layout.addWidget(diag_group)

        # Grupo: Configuração de Diagnósticos
        config_group = self.create_styled_groupbox(
            "Configurações", self.COLORS['diagnostics']
        )
        config_layout = QFormLayout()

        self.chk_enable_diagnostics = QCheckBox("Habilitar todos os diagnósticos")
        self.chk_enable_diagnostics.setChecked(True)
        config_layout.addRow(self.chk_enable_diagnostics)

        self.spin_sample_rate = QSpinBox()
        self.spin_sample_rate.setRange(1, 1000)
        self.spin_sample_rate.setValue(100)
        self.spin_sample_rate.setSuffix(" Hz")
        config_layout.addRow("Taxa de Amostragem:", self.spin_sample_rate)

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        layout.addStretch()
        return tab

    def create_presets_section(self):
        """Cria a seção de presets"""
        group = QGroupBox("Configurações Rápidas")
        group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                color: #ffffff;
                border: 1px solid #666;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)

        layout = QHBoxLayout()

        # Botões de preset
        presets = [
            ("Startup", self.load_startup_preset),
            ("Ótimo", self.load_optimal_preset),
            ("Alta Densidade", self.load_high_density_preset),
            ("Alta Temperatura", self.load_high_temp_preset),
            ("Segurança", self.load_safe_preset),
        ]

        for name, callback in presets:
            btn = QPushButton(name)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #444;
                    color: white;
                    padding: 8px;
                    border: 1px solid #555;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: #555;
                }
                QPushButton:pressed {
                    background-color: #333;
                }
            """)
            btn.clicked.connect(callback)
            layout.addWidget(btn)

        group.setLayout(layout)
        return group

    def create_styled_groupbox(self, title, color):
        """Cria um QGroupBox estilizado"""
        group = QGroupBox(title)
        group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: bold;
                color: {color};
                border: 2px solid {color};
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                background-color: #222;
            }}
        """)
        return group

    def _make_spinbox(self, val, min_v, max_v, step):
        """Cria um QDoubleSpinBox padronizado"""
        sb = QDoubleSpinBox()
        sb.setRange(min_v, max_v)
        sb.setValue(val)
        sb.setSingleStep(step)
        sb.setDecimals(2 if step < 0.1 else 1)
        sb.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #333;
                color: white;
                border: 1px solid #555;
                padding: 5px;
                border-radius: 3px;
            }
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
                width: 15px;
                background-color: #444;
                border: 1px solid #555;
            }
        """)
        sb.valueChanged.connect(self.on_param_change)
        return sb

    def _make_value_label(self, text):
        """Cria um label de valor"""
        label = QLabel(text)
        label.setStyleSheet("color: #888; font-size: 11px;")
        return label

    def setup_presets(self):
        """Configura os presets padrão"""
        self.presets = {
            'startup': {
                'B_t': 2.0, 'I_p': 5.0, 'n_e': 0.5,
                'temperature': 5.0, 'beta': 1.0
            },
            'optimal': {
                'B_t': self.DEFAULT_VALUES['B_T'],
                'I_p': self.DEFAULT_VALUES['I_P'],
                'n_e': self.DEFAULT_VALUES['N_E'],
                'temperature': 15.0, 'beta': 3.0
            },
            'high_density': {
                'B_t': 6.0, 'I_p': 15.0, 'n_e': 3.0,
                'temperature': 12.0, 'beta': 2.5
            },
            'high_temp': {
                'B_t': 7.0, 'I_p': 20.0, 'n_e': 0.8,
                'temperature': 30.0, 'beta': 4.0
            },
            'safe': {
                'B_t': 3.0, 'I_p': 8.0, 'n_e': 0.7,
                'temperature': 10.0, 'beta': 1.5
            }
        }

    def on_mode_toggle(self, checked):
        """Lida com a alternância do modo manual/automático"""
        # Atualiza estado dos controles
        self.slider_nbi.setEnabled(checked)
        self.slider_ecrh.setEnabled(checked)
        self.slider_icrh.setEnabled(checked)

        # Emite sinal
        self.mode_changed.emit(checked)

        # Atualiza status
        mode = "MANUAL" if checked else "AUTOMÁTICO (PID)"
        self.status_label.setText(f"⚙️ Modo: {mode}")
        self.status_label.setStyleSheet(
            f"color: {'#ffaa00' if checked else '#33ff33'}; padding: 5px; background-color: #2a2a2a;")

    def on_heating_mode_changed(self, mode):
        """Lida com mudança no modo de aquecimento"""
        is_manual = (mode == "Manual")
        self.chk_manual.setChecked(is_manual)
        self.status_label.setText(f"🔥 Modo de Aquecimento: {mode}")

    def on_param_change(self):
        """Lida com mudanças em qualquer parâmetro"""
        # Atualiza labels dos sliders
        self.lbl_nbi.setText(f"{self.slider_nbi.value()} MW")
        self.lbl_ecrh.setText(f"{self.slider_ecrh.value()} MW")
        self.lbl_icrh.setText(f"{self.slider_icrh.value()} MW")

        # Calcula potência total
        total_power = (self.slider_nbi.value() +
                       self.slider_ecrh.value() +
                       self.slider_icrh.value())
        self.lbl_total_power.setText(f"Total: {total_power} MW")

        # Atualiza aspect ratio
        aspect = self.spin_major_radius.value() / self.spin_minor_radius.value()
        self.lbl_aspect_ratio.setText(f"{aspect:.2f}")

        # Atualiza diagnósticos
        self.update_diagnostics()

        # Empacota dados
        data = {
            'B_t': self.spin_bt.value(),
            'I_p': self.spin_ip.value(),
            'n_target': self.spin_density.value(),
            'temperature': self.spin_temperature.value(),
            'beta': self.spin_beta.value(),
            'q': self.spin_q.value(),
            'major_radius': self.spin_major_radius.value(),
            'minor_radius': self.spin_minor_radius.value(),
            'P_nbi': float(self.slider_nbi.value()),
            'P_ecrh': float(self.slider_ecrh.value()),
            'P_icrh': float(self.slider_icrh.value()),
            'P_total': float(total_power),
            'fuel_ratio': self.combo_fuel_ratio.currentText(),
            'fuel_rate': self.spin_fuel_rate.value(),
            'confinement_time': self.spin_confinement.value(),
            'sample_rate': self.spin_sample_rate.value(),
            'diagnostics_enabled': self.chk_enable_diagnostics.isChecked(),
            'manual_mode': self.chk_manual.isChecked(),
            'heating_mode': self.combo_heating_mode.currentText()
        }

        # Verifica mudanças significativas
        changed_params = []
        for key, value in data.items():
            if key in self.last_values and self.last_values[key] != value:
                changed_params.append(key)
            self.last_values[key] = value

        if changed_params:
            self.status_label.setText(f"📊 Parâmetros atualizados: {', '.join(changed_params[:3])}")

        # Emite sinal com os dados
        self.params_changed.emit(data)

    def update_diagnostics(self):
        """Atualiza os valores dos diagnósticos"""
        # Calcula valores simulados
        q_val = self.spin_q.value()
        beta_val = self.spin_beta.value()

        # Atualiza labels
        self.lbl_q_value.setText(f"{q_val:.1f}")
        self.lbl_beta_value.setText(f"{beta_val:.1f}%")

        # Atualiza cores baseadas em limites de segurança
        q_color = "#ff3333" if q_val < 2.0 else "#33ff33"
        beta_color = "#ff3333" if beta_val > self.DEFAULT_VALUES['BETA_MAX'] * 100 else "#33ff33"

        self.lbl_q_value.setStyleSheet(f"color: {q_color}; font-weight: bold;")
        self.lbl_beta_value.setStyleSheet(f"color: {beta_color}; font-weight: bold;")

    def load_startup_preset(self):
        """Carrega preset de startup"""
        self._apply_preset('startup')
        self.preset_loaded.emit('startup')

    def load_optimal_preset(self):
        """Carrega preset ótimo"""
        self._apply_preset('optimal')
        self.preset_loaded.emit('optimal')

    def load_high_density_preset(self):
        """Carrega preset de alta densidade"""
        self._apply_preset('high_density')
        self.preset_loaded.emit('high_density')

    def load_high_temp_preset(self):
        """Carrega preset de alta temperatura"""
        self._apply_preset('high_temp')
        self.preset_loaded.emit('high_temp')

    def load_safe_preset(self):
        """Carrega preset de segurança"""
        self._apply_preset('safe')
        self.preset_loaded.emit('safe')

    def _apply_preset(self, preset_name):
        """Aplica um preset específico"""
        if preset_name not in self.presets:
            return

        preset = self.presets[preset_name]

        # Aplica valores
        self.spin_bt.setValue(preset.get('B_t', self.DEFAULT_VALUES['B_T']))
        self.spin_ip.setValue(preset.get('I_p', self.DEFAULT_VALUES['I_P']))
        self.spin_density.setValue(preset.get('n_e', self.DEFAULT_VALUES['N_E']))
        self.spin_temperature.setValue(preset.get('temperature', 10.0))
        self.spin_beta.setValue(preset.get('beta', 2.0))

        # Configura modo automático
        self.chk_manual.setChecked(False)
        self.combo_heating_mode.setCurrentText("PID Automático")

        # Reseta potências
        self.slider_nbi.setValue(0)
        self.slider_ecrh.setValue(0)
        self.slider_icrh.setValue(0)

        # Atualiza status
        self.status_label.setText(f"✅ Preset '{preset_name}' carregado")
        self.status_label.setStyleSheet("color: #33ff33; padding: 5px; background-color: #2a2a2a;")

        # Força atualização
        self.on_param_change()

    def get_current_params(self):
        """Retorna os parâmetros atuais"""
        data = {
            'B_t': self.spin_bt.value(),
            'I_p': self.spin_ip.value(),
            'n_target': self.spin_density.value(),
            'temperature': self.spin_temperature.value(),
            'beta': self.spin_beta.value()
        }
        return data