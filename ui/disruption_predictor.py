"""Preditor de Disrupções"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import QTimer
import random


class DisruptionPredictor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IA Predictor de Disrupção")
        self.resize(300, 150)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Probabilidade de Disrupção (Próx 500ms):"))
        self.bar = QProgressBar()
        layout.addWidget(self.bar)

        self.lbl = QLabel("Status: ANALISANDO...")
        layout.addWidget(self.lbl)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_prediction)
        self.timer.start(500)
        self.data_source = None

    def set_simulation_data(self, data):
        self.data_source = data

    def update_prediction(self):
        # Simula uma inferência de IA
        risk = random.randint(0, 10)
        if self.data_source and self.data_source['q95']:
            last_q = self.data_source['q95'][-1]
            if last_q < 2.5: risk += 50
            if last_q < 2.1: risk += 40

        self.bar.setValue(risk)
        if risk > 80:
            self.bar.setStyleSheet("QProgressBar::chunk { background-color: red; }")
            self.lbl.setText("Status: PERIGO IMINENTE!")
        elif risk > 40:
            self.bar.setStyleSheet("QProgressBar::chunk { background-color: orange; }")
            self.lbl.setText("Status: ALERTA")
        else:
            self.bar.setStyleSheet("QProgressBar::chunk { background-color: green; }")
            self.lbl.setText("Status: SEGURO")