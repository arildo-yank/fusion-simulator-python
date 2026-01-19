"""Calculadora de Breakeven"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QDoubleSpinBox, QPushButton


class BreakevenCalculator(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculadora de Breakeven (Lawson)")
        self.resize(300, 200)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Densidade (10^20 m-3):"))
        self.sb_n = QDoubleSpinBox();
        self.sb_n.setValue(1.0)
        layout.addWidget(self.sb_n)

        layout.addWidget(QLabel("Tempo Confinamento (s):"))
        self.sb_tau = QDoubleSpinBox();
        self.sb_tau.setValue(3.0)
        layout.addWidget(self.sb_tau)

        self.lbl_res = QLabel("N * Tau = ?")
        self.lbl_res.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(self.lbl_res)

        btn = QPushButton("Calcular")
        btn.clicked.connect(self.calc)
        layout.addWidget(btn)

    def calc(self):
        nt = self.sb_n.value() * self.sb_tau.value()
        status = "IGNIÇÃO POSSÍVEL" if nt > 3.0 else "ABAIXO DO CRITÉRIO"
        color = "green" if nt > 3.0 else "red"
        self.lbl_res.setText(f"Produto n*tau: {nt:.2f}\n{status}")
        self.lbl_res.setStyleSheet(f"color: {color}; font-size: 16px; font-weight: bold;")