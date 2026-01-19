"""
Arquivo: ui/widgets.py
Descrição: Biblioteca de widgets visuais para o FusionSim2.
           Inclui gráficos, medidores, painéis de alarme e visualizadores.
"""
import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QProgressBar, QLabel,
                             QListWidget, QListWidgetItem, QTableWidget,
                             QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont

# Configuração Global do PyQtGraph
pg.setConfigOption('background', '#1e1e1e')
pg.setConfigOption('foreground', 'd')
pg.setConfigOptions(antialias=True)


class TelemetryPlot(pg.PlotWidget):
    """Gráfico de linha única com alvo opcional"""

    def __init__(self, title, unit, color, y_range=None, show_target_line=False, target_value=0):
        super().__init__()
        self.setTitle(title, color='w', size='10pt')
        self.setLabel('left', unit)
        self.showGrid(x=True, y=True, alpha=0.3)
        if y_range:
            self.setYRange(y_range[0], y_range[1])

        self.curve = self.plot(pen=pg.mkPen(color=color, width=2))
        self.data_buffer = np.zeros(200)

        if show_target_line:
            self.addLine(y=target_value, pen=pg.mkPen('g', style=Qt.PenStyle.DashLine))

    def update_data(self, value):
        self.data_buffer[:-1] = self.data_buffer[1:]
        self.data_buffer[-1] = value
        self.curve.setData(self.data_buffer)


class MultiParameterPlot(pg.PlotWidget):
    """Gráfico capaz de mostrar múltiplas curvas simultâneas"""

    def __init__(self):
        super().__init__()
        self.setTitle("Telemetria Combinada", color='w', size='10pt')
        self.showGrid(x=True, y=True, alpha=0.3)
        self.addLegend()
        self.curves = []
        self.buffers = []

    def add_curve(self, name, color, unit):
        curve = self.plot(name=f"{name} [{unit}]", pen=pg.mkPen(color=color, width=2))
        self.curves.append(curve)
        self.buffers.append(np.zeros(200))

    def update_data(self, values):
        # values deve ser uma lista com o mesmo tamanho das curvas
        for i, val in enumerate(values):
            if i < len(self.curves):
                self.buffers[i][:-1] = self.buffers[i][1:]
                self.buffers[i][-1] = val
                self.curves[i].setData(self.buffers[i])


class PerformanceGauge(QWidget):
    """Medidor estilo barra de progresso com limites de alerta"""

    def __init__(self, title, min_val, max_val, warning_threshold):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)

        self.header = QLabel(f"{title}: 0.00")
        self.header.setStyleSheet("font-weight: bold; color: #aaa;")
        layout.addWidget(self.header)

        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)  # Mais precisão
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet("QProgressBar::chunk { background-color: #00aaff; }")
        layout.addWidget(self.bar)

        self.min_v = min_val
        self.max_v = max_val
        self.warn = warning_threshold
        self.title = title

    def set_value(self, val):
        self.header.setText(f"{self.title}: {val:.2f}")

        # Normaliza para 0-1000
        norm = (val - self.min_v) / (self.max_v - self.min_v)
        progress = int(np.clip(norm, 0, 1) * 1000)
        self.bar.setValue(progress)

        # Muda cor se passar do limite
        if val >= self.warn and self.warn > 0:  # Lógica simples de alerta (High = Bad)
            self.bar.setStyleSheet("QProgressBar::chunk { background-color: #ff3333; }")
        else:
            self.bar.setStyleSheet("QProgressBar::chunk { background-color: #00aaff; }")


class AlarmPanel(QWidget):
    """Lista de alarmes ativos"""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        lbl = QLabel("ALARMES ATIVOS")
        lbl.setStyleSheet("color: red; font-weight: bold; background: #330000; padding: 5px;")
        layout.addWidget(lbl)

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("background: #111; border: 1px solid #555;")
        layout.addWidget(self.list_widget)

    def update_alarms(self, alarm_list):
        self.list_widget.clear()
        if not alarm_list:
            item = QListWidgetItem("✅ SYSTEM NORMAL")
            item.setForeground(QColor("#00ff00"))
            self.list_widget.addItem(item)
            return

        for title, desc, severity in alarm_list:
            item = QListWidgetItem(f"[{severity}] {title}: {desc}")
            if severity == "CRITICAL":
                item.setForeground(QColor("#ff0000"))
                item.setBackground(QColor("#330000"))
            else:
                item.setForeground(QColor("#ffaa00"))
            self.list_widget.addItem(item)


class DataLoggerWidget(QTableWidget):
    """Tabela de log de dados recentes"""

    def __init__(self):
        super().__init__(0, 4)
        self.setHorizontalHeaderLabels(["Tempo", "Temp (keV)", "Densidade", "Status"])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.verticalHeader().setVisible(False)
        self.setStyleSheet("gridline-color: #333; color: #ddd;")

    def add_entry(self, state):
        row = self.rowCount()
        self.insertRow(row)

        self.setItem(row, 0, QTableWidgetItem(f"{state['time']:.2f}"))
        self.setItem(row, 1, QTableWidgetItem(f"{state['T_keV']:.2f}"))
        self.setItem(row, 2, QTableWidgetItem(f"{state['density']:.2e}"))
        self.setItem(row, 3, QTableWidgetItem(state['status']))

        self.scrollToBottom()
        # Limita a 50 linhas para não travar
        if row > 50:
            self.removeRow(0)


# Inclui o ReactorWidget antigo para compatibilidade
from config.reactor_specs import ReactorSpecs
from physics.electromagnetics.flux_surfaces import FluxSurfaceCalculator


class ReactorWidget(pg.PlotWidget):
    def __init__(self):
        super().__init__()
        self.setTitle("Monitor de Plasma em Tempo Real (2D)", size='10pt')
        self.setAspectLocked(True)
        self.hideAxis('bottom')
        self.hideAxis('left')
        self.specs = ReactorSpecs()
        self.calc = FluxSurfaceCalculator(self.specs)
        Rw, Zw = self.calc.get_first_wall()
        self.plot(Rw, Zw, pen=pg.mkPen(color='gray', width=3))
        self.layers = []
        colors = ['#ff0000', '#ff4000', '#ff8000', '#ffbf00', '#ffff00']
        for i in range(5):
            curve = self.plot(pen=pg.mkPen(color=colors[i], width=1))
            self.layers.append(curve)

    def update_plasma(self, T_keV, instability_active):
        shake = np.random.uniform(-0.05, 0.05) if instability_active else 0.0
        expansion = min(T_keV / 50.0, 0.1)
        radii = np.linspace(0.2, 1.0 + expansion + shake, 5)
        for i, curve in enumerate(self.layers):
            R, Z = self.calc.generate_surface(radii[i])
            curve.setData(R, Z)