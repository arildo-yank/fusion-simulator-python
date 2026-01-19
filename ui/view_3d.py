"""
Arquivo: ui/view_3d.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Visualizador 3D do Tokamak usando OpenGL.
           Renderiza a superfície do plasma, bobinas e linhas de campo.
           Versão cientificamente precisa com geometria D-Shape realista.
"""
import numpy as np
import pyqtgraph.opengl as gl
from PyQt6 import QtGui  # <--- FALTAVA ISSO
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import QTimer

# Imports do Projeto
from config.reactor_specs import ReactorSpecs
from physics.electromagnetics.flux_surfaces import FluxSurfaceCalculator
# Ajuste: Usamos a classe que já criamos antes
from physics.electromagnetics.magnetic_fields import MagneticFieldProfile


class Tokamak3DWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tokamak 3D - Câmara de Vácuo Virtual")
        self.resize(1200, 900)
        self.setStyleSheet("background-color: #0a0a1a;")

        layout = QVBoxLayout(self)
        self.view = gl.GLViewWidget()
        self.view.opts['distance'] = 25  # Distância da câmera
        self.view.opts['fov'] = 45  # Campo de visão mais natural
        layout.addWidget(self.view)

        self.specs = ReactorSpecs()
        self.calc = FluxSurfaceCalculator(self.specs)
        self.field_calc = MagneticFieldProfile(self.specs.R_major, self.specs.a_minor)

        self.init_scene()

        # Animação da rotação (vórtice)
        self.phase = 0.0
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(33)  # ~30 FPS para animação suave

    def init_scene(self):
        """Inicializa a cena 3D com todos os componentes do tokamak"""
        # 1. Grade de Referência (Transparente)
        grid = gl.GLGridItem(size=QtGui.QVector3D(20, 20, 1))
        grid.scale(2, 2, 1)
        grid.setColor((0.3, 0.3, 0.5, 0.2))
        self.view.addItem(grid)

        # 2. Bobinas Toroidais (TF Coils)
        self.tf_coils = []
        n_coils = self.specs.n_tf_coils
        for i in range(n_coils):
            angle = 2 * np.pi * i / n_coils
            coil = self.create_tf_coil(angle)
            self.view.addItem(coil)
            self.tf_coils.append(coil)

        # 3. Bobinas Poloidais (PF Coils)
        self.pf_coils = self.create_pf_coils()
        for coil in self.pf_coils:
            self.view.addItem(coil)

        # 4. Câmara de Vácuo (Vacuum Vessel)
        self.vessel = self.create_vacuum_vessel()
        self.view.addItem(self.vessel)

        # 5. Plasma (Superfície de Fluxo)
        self.plasma_mesh = self.create_plasma_surface()
        self.view.addItem(self.plasma_mesh)

        # 6. Linhas de Campo Magnético
        self.field_lines = []
        self.create_field_lines()

        # 7. Divertor (Inferior e Superior)
        self.divertor = self.create_divertor()
        self.view.addItem(self.divertor)

        # 8. Limiter (opcional)
        self.limiter = self.create_limiter()
        if self.limiter:
            self.view.addItem(self.limiter)

    def create_tf_coil(self, angle):
        """Cria uma bobina toroidal D-Shape realista"""
        R0 = self.specs.R_major
        a_coil = self.specs.a_minor * 1.3  # Bobina maior que o plasma
        coil_points = 32

        theta = np.linspace(0, 2 * np.pi, coil_points)
        R = R0 + a_coil * np.cos(theta + self.specs.triangularity * np.sin(theta))
        Z = a_coil * self.specs.elongation * np.sin(theta)

        cos_a = np.cos(angle)
        sin_a = np.sin(angle)

        x = R * cos_a
        y = R * sin_a
        z = Z

        points = np.column_stack([x, y, z])

        coil = gl.GLLinePlotItem(pos=points, width=3,
                                 color=(0.2, 0.6, 1.0, 0.8),  # Azul claro
                                 mode='line_strip')
        return coil

    def create_pf_coils(self):
        """Cria bobinas poloidais em posições típicas"""
        coils = []
        R0 = self.specs.R_major

        pf_positions = [
            (R0 + 3.0, 4.0),  # Superior externa
            (R0 + 3.0, -4.0),  # Inferior externa
            (R0 - 2.5, 3.0),  # Superior interna
            (R0 - 2.5, -3.0),  # Inferior interna
            (R0 - 2.5, 0.0),  # Solenoide central
        ]

        for R, Z in pf_positions:
            theta = np.linspace(0, 2 * np.pi, 60)
            radius = 0.3  # Espessura da bobina

            x = R * np.cos(theta)
            y = R * np.sin(theta)
            z = np.full_like(theta, Z)

            points = np.column_stack([x, y, z])
            coil = gl.GLLinePlotItem(pos=points, width=4,
                                     color=(0.8, 0.4, 0.1, 0.9),  # Laranja Cobre
                                     mode='line_strip')
            coils.append(coil)

        return coils

    def create_vacuum_vessel(self):
        """Cria a câmara de vácuo D-Shape (Wireframe)"""
        R0 = self.specs.R_major
        a_vessel = self.specs.a_minor * 1.15

        # Revolução do perfil D-Shape
        phi = np.linspace(0, 2 * np.pi, 40)
        theta = np.linspace(0, 2 * np.pi, 40)

        verts = []
        for i, phi_i in enumerate(phi):
            cos_phi = np.cos(phi_i)
            sin_phi = np.sin(phi_i)

            for j, theta_j in enumerate(theta):
                r = a_vessel
                R_local = R0 + r * np.cos(theta_j + self.specs.triangularity * np.sin(theta_j))
                Z_local = r * self.specs.elongation * np.sin(theta_j)

                x = R_local * cos_phi
                y = R_local * sin_phi
                z = Z_local

                verts.append([x, y, z])

        verts = np.array(verts)

        vessel = gl.GLLinePlotItem(pos=verts, width=0.5,
                                   color=(0.5, 0.5, 0.5, 0.2),  # Cinza fantasma
                                   mode='line_strip')
        return vessel

    def create_plasma_surface(self):
        """Cria a superfície do plasma com geometria D-Shape realista"""
        R_2d, Z_2d = self.calc.generate_surface(rho_norm=1.0, n_points=50)

        phi = np.linspace(0, 2 * np.pi, 80)
        verts = []
        faces = []

        for i, phi_i in enumerate(phi):
            cos_phi = np.cos(phi_i)
            sin_phi = np.sin(phi_i)

            for R, Z in zip(R_2d, Z_2d):
                x = R * cos_phi
                y = R * sin_phi
                z = Z
                verts.append([x, y, z])

        verts = np.array(verts)

        n_phi = len(phi)
        n_theta = len(R_2d)

        for i in range(n_phi):
            for j in range(n_theta - 1):
                i_next = (i + 1) % n_phi

                v00 = i * n_theta + j
                v01 = i * n_theta + (j + 1)
                v10 = i_next * n_theta + j
                v11 = i_next * n_theta + (j + 1)

                faces.append([v00, v01, v10])
                faces.append([v10, v01, v11])

        faces = np.array(faces)

        plasma = gl.GLMeshItem(vertexes=verts, faces=faces, smooth=True,
                               color=(1.0, 0.3, 0.1, 0.3),
                               shader='balloon', glOptions='additive')

        return plasma

    def create_field_lines(self):
        """Cria linhas de campo magnético realistas"""
        n_lines = 6
        n_points = 300

        for i in range(n_lines):
            r0 = self.specs.a_minor * (0.4 + 0.5 * i / n_lines)
            theta0 = np.pi * i / 3
            phi0 = 0

            points = self.trace_field_line(r0, theta0, phi0, n_points)

            line = gl.GLLinePlotItem(pos=points, width=2.0,
                                     color=(0.0, 1.0, 1.0, 0.8),  # Ciano Neon
                                     antialias=True)
            self.view.addItem(line)
            self.field_lines.append(line)

    def trace_field_line(self, r, theta, phi, n_steps):
        points = []
        step_size = 0.05

        for _ in range(n_steps):
            R = self.specs.R_major + r * np.cos(theta + self.specs.triangularity * np.sin(theta))
            x = R * np.cos(phi)
            y = R * np.sin(phi)
            z = r * self.specs.elongation * np.sin(theta)

            points.append([x, y, z])

            # Avança seguindo o q-profile (helicoidal)
            q_val = self.specs.q_profile(r / self.specs.a_minor)
            dphi = step_size
            dtheta = step_size / q_val  # Quanto maior q, menos voltas poloidais

            phi += dphi
            theta += dtheta

        return np.array(points)

    def create_divertor(self):
        """Cria a estrutura do divertor"""
        R_div = self.specs.R_major
        Z_div = -self.specs.a_minor * self.specs.elongation * 1.1

        theta = np.linspace(0, 2 * np.pi, 60)
        x = R_div + 1.5 * np.cos(theta)
        y = R_div + 1.5 * np.sin(theta)  # Errado, divertor é um anel

        # Divertor é um anel na base
        verts = []
        for angle in np.linspace(0, 2 * np.pi, 60):
            x = R_div * np.cos(angle)
            y = R_div * np.sin(angle)
            z = Z_div
            verts.append([x, y, z])

        divertor = gl.GLLinePlotItem(pos=np.array(verts), width=3,
                                     color=(0.5, 0.5, 0.5, 1.0),
                                     mode='line_strip')
        return divertor

    def create_limiter(self):
        if not self.specs.has_limiter: return None
        return None

    def animate(self):
        """Anima a cena"""
        self.view.orbit(0.2, 0)
        self.phase += 0.02

        # Pulsação
        pulse = 1.0 + 0.02 * np.sin(self.phase * 5)
        self.plasma_mesh.scale(pulse, pulse, pulse, local=False)

    def update_simulation_state(self, T_keV):
        """Atualiza cor baseada na temperatura"""
        T_norm = min(T_keV / 20.0, 1.0)

        # Cor dinâmica: Frio (Vermelho) -> Quente (Branco/Azul)
        r = 1.0
        g = 0.2 + 0.8 * T_norm
        b = 0.1 + 0.9 * T_norm
        alpha = 0.3 + 0.4 * T_norm  # Fica mais sólido quando quente

        self.plasma_mesh.setColor((r, g, b, alpha))