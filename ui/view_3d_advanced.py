"""
Arquivo: ui/view_3d_advanced.py
Autor: Arildo Yank
Data: 19/01/2026
Descrição: High-Fidelity Tokamak Engine (v8.0 - Platinum Visuals + Neutrons).
           - INCLUSO: Simulação de Nêutrons (projéteis balísticos) escapando do confinamento.
           - INCLUSO: Visual do Plasma com Glow e Tremor Térmico.
           - INCLUSO: HUD com conversão para Celsius.
"""
import math
import random
import time
from collections import deque
from dataclasses import dataclass

from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtCore import Qt, QTimer, QPoint, QRectF
from PyQt6.QtGui import QVector3D, QColor, QFont, QPainter, QPen, QBrush
from OpenGL.GL import *
from OpenGL.GLU import *

from config.reactor_specs import ReactorSpecs


@dataclass
class ConfinementParticle:
    """Partícula de Plasma (Prótons/Íons) - Presa no campo magnético"""
    rho: float
    theta: float
    phi: float
    speed: float
    q_val: float
    trail: deque

    def __init__(self):
        self.trail = deque(maxlen=15)
        self.reset()

    def reset(self):
        self.rho = random.uniform(0.1, 0.90)
        self.theta = random.uniform(0, 6.28)
        self.phi = random.uniform(0, 6.28)
        self.q_val = 1.0 + 2.5 * (self.rho ** 2)
        self.speed = random.uniform(2.5, 5.0)
        self.trail.clear()

    def update(self, dt, R0, a, k, d, temp_kev=0.0):
        # Movimento Confinado (Magnético)
        safe_dt = min(dt, 0.04)
        d_phi = self.speed * safe_dt
        d_theta = d_phi / self.q_val
        self.phi += d_phi
        self.theta += d_theta

        r_local = self.rho * a
        eff_theta = self.theta + d * math.sin(self.theta)
        base_R = R0 + r_local * math.cos(eff_theta)
        base_Z = r_local * k * math.sin(self.theta)

        x = base_R * math.cos(self.phi)
        y = base_R * math.sin(self.phi)
        z = base_Z

        # Tremor Térmico (Jitter)
        if temp_kev > 0.1:
            jitter_scale = 0.03 * math.sqrt(temp_kev)
            x += random.uniform(-jitter_scale, jitter_scale)
            y += random.uniform(-jitter_scale, jitter_scale)
            z += random.uniform(-jitter_scale, jitter_scale)

        pos = QVector3D(x, y, z)
        self.trail.append(pos)


class NeutronProjectile:
    """Partícula de Nêutron - Ignora o campo magnético (Balística)"""

    def __init__(self, R0, k):
        # Nasce no núcleo quente
        angle_phi = random.uniform(0, 6.28)
        r_birth = random.uniform(0, 0.5)
        theta_birth = random.uniform(0, 6.28)

        # Posição inicial
        x = (R0 + r_birth * math.cos(theta_birth)) * math.cos(angle_phi)
        y = (R0 + r_birth * math.cos(theta_birth)) * math.sin(angle_phi)
        z = r_birth * k * math.sin(theta_birth)

        self.pos = QVector3D(x, y, z)

        # Direção aleatória (explosão)
        dir_theta = random.uniform(0, 6.28)
        dir_phi = random.uniform(0, 6.28)

        # Velocidade muito alta
        speed = random.uniform(0.8, 1.2)
        self.vel = QVector3D(
            speed * math.sin(dir_theta) * math.cos(dir_phi),
            speed * math.sin(dir_theta) * math.sin(dir_phi),
            speed * math.cos(dir_theta)
        )

        self.life = 1.0  # Tempo de vida visual

    def update(self):
        # Move em linha reta (ignora magnetismo)
        self.pos += self.vel * 2.5
        self.life -= 0.04

    def is_dead(self):
        return self.life <= 0


class TokamakGLWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.specs = ReactorSpecs()

        self.cam_dist = 38.0
        self.cam_rot = QVector3D(20, -40, 0)
        self.last_mouse = QPoint()

        self.temp_kev = 0.0
        self.density = 0.0
        self.sim_speed = 1.0
        self.cutaway = False

        self.particles = [ConfinementParticle() for _ in range(2000)]
        self.neutrons = []  # Lista de nêutrons

        self.frame_times = deque(maxlen=60)
        self.last_time = time.time()
        self.fps = 0.0

        self.timer = QTimer()
        self.timer.timeout.connect(self.game_loop)
        self.timer.start(16)

    def initializeGL(self):
        glClearColor(0.01, 0.01, 0.015, 1.0)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LINE_SMOOTH)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_POSITION, [30.0, 50.0, 30.0, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.9, 1.0])

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = w / max(h, 1)
        gluPerspective(45.0, aspect, 0.1, 500.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        curr = time.time()
        self.frame_times.append(curr - self.last_time)
        self.last_time = curr
        self.fps = len(self.frame_times) / (sum(self.frame_times) + 1e-6)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        glTranslatef(0, 0, -self.cam_dist)
        glRotatef(self.cam_rot.x(), 1, 0, 0)
        glRotatef(self.cam_rot.y(), 0, 1, 0)

        self.draw_coils()
        self.draw_vessel()

        if self.temp_kev > 0.1:
            self.draw_plasma()

            # Desenha Nêutrons se houver fusão (> 2.0 keV)
            if self.temp_kev > 2.0:
                self.draw_neutrons()

        self.draw_hud()

    def draw_coils(self):
        glDisable(GL_LIGHTING)
        glLineWidth(1.5)
        glColor4f(0.0, 0.2, 0.4, 0.15)
        n_coils = 18
        R0 = 6.2
        r_coil = 3.6
        for i in range(n_coils):
            glPushMatrix()
            glRotatef((i / n_coils) * 360.0, 0, 0, 1)
            glBegin(GL_LINE_LOOP)
            steps = 32
            for j in range(steps):
                t = (j / steps) * 6.28
                glVertex3f(R0 + r_coil * math.cos(t + 0.3 * math.sin(t)), 0, r_coil * 1.8 * math.sin(t))
            glEnd()
            glPopMatrix()

    def draw_vessel(self):
        if self.cutaway:
            glClipPlane(GL_CLIP_PLANE0, [0.0, -1.0, 0.0, 0.0])
            glEnable(GL_CLIP_PLANE0)

        glEnable(GL_LIGHTING)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, [0.02, 0.02, 0.02, 1.0])
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, [0.05, 0.05, 0.07, 0.1])
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [0.7, 0.7, 0.7, 1.0])
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 100.0)
        self.render_torus(6.2, 2.15, 1.7, 0.33, False)

        glDisable(GL_LIGHTING)
        glLineWidth(1.0)
        glColor4f(0.15, 0.15, 0.2, 0.08)
        self.render_torus(6.2, 2.15, 1.7, 0.33, True)

        if self.cutaway: glDisable(GL_CLIP_PLANE0)

    def draw_plasma(self):
        glDisable(GL_LIGHTING)
        glDepthMask(GL_FALSE)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)

        ratio = self.temp_kev / 15.0
        intensity = min(ratio, 1.0)

        glColor4f(1.0, 0.9, 0.6, 0.2 * intensity)
        self.render_torus(6.2, 1.2, 1.7, 0.33, False)
        glColor4f(0.8, 0.4, 0.1, 0.1 * intensity)
        self.render_torus(6.2, 2.0, 1.7, 0.33, False)

        glLineWidth(1.0 + (2.5 * intensity))
        glBegin(GL_LINES)
        for p in self.particles:
            if len(p.trail) < 2: continue
            hotness = 1.0 - p.rho
            r, g, b = 1.0, 0.3 + (0.7 * hotness), 0.2 * hotness
            if intensity > 0.8:
                overdrive = (intensity - 0.8) * 5.0
                r, g, b = min(1.0, r + 0.2 * overdrive), min(1.0, g + 0.3 * overdrive), min(1.0, b + 0.6 * overdrive)
            glColor4f(r, g, b, 0.9 * intensity * (0.5 + 0.5 * hotness))

            prev = p.trail[0]
            for curr in list(p.trail)[1:]:
                glVertex3f(prev.x(), prev.y(), prev.z())
                glVertex3f(curr.x(), curr.y(), curr.z())
                prev = curr
        glEnd()
        glDepthMask(GL_TRUE)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def draw_neutrons(self):
        """Desenha nêutrons como traços de energia ciano"""
        if not self.neutrons: return
        glDisable(GL_LIGHTING)
        glLineWidth(2.0)
        glBegin(GL_LINES)
        for n in self.neutrons:
            glColor4f(0.2, 0.9, 1.0, n.life)  # Ciano Fade-out
            start = n.pos
            end = n.pos - (n.vel * 1.5)
            glVertex3f(start.x(), start.y(), start.z())
            glVertex3f(end.x(), end.y(), end.z())
        glEnd()

    def render_torus(self, R0, a, k, d, wireframe=False):
        if wireframe: glPolygonMode(GL_FRONT_AND_BACK, GL_LINE)
        rings, sides = 45, 24
        for i in range(rings):
            phi1 = (i / rings) * 6.28
            phi2 = ((i + 1) / rings) * 6.28
            glBegin(GL_QUAD_STRIP)
            for j in range(sides + 1):
                theta = (j / sides) * 6.28
                eff_theta = theta + d * math.sin(theta)
                R1 = R0 + a * math.cos(eff_theta)
                Z1 = a * k * math.sin(theta)
                nx, ny, nz = math.cos(theta) * math.cos(phi1), math.cos(theta) * math.sin(phi1), math.sin(theta)
                glNormal3f(nx, ny, nz)
                glVertex3f(R1 * math.cos(phi1), R1 * math.sin(phi1), Z1)
                glVertex3f(R1 * math.cos(phi2), R1 * math.sin(phi2), Z1)
            glEnd()
        if wireframe: glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)

    def draw_hud(self):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(20, 20, 310, 140)
        painter.setBrush(QBrush(QColor(0, 0, 0, 160)))
        painter.setPen(QPen(QColor(255, 200, 0)))
        painter.drawRoundedRect(rect, 8, 8)

        painter.setPen(QColor(255, 255, 255))
        font = QFont("Consolas", 10, QFont.Weight.Bold)
        painter.setFont(font)
        x, y = 35, 50
        painter.drawText(x, y, "PLASMA DIAGNOSTICS (REAL-TIME)")

        font.setWeight(QFont.Weight.Normal)
        painter.setFont(font)
        y += 25
        temp_c_million = self.temp_kev * 11.6
        painter.drawText(x, y, f"CORE TEMP:  {self.temp_kev:.1f} keV  ({temp_c_million:.1f} M°C)")
        y += 20
        painter.drawText(x, y, f"DENSITY:    {self.density:.1e} m⁻³")
        y += 20
        painter.drawText(x, y, f"PARTICLES:  {len(self.particles)} + {len(self.neutrons)}n")
        y += 20

        fps_col = QColor(0, 255, 0) if self.fps > 30 else QColor(255, 100, 0)
        painter.setPen(fps_col)
        painter.drawText(x, y, f"RENDER FPS: {self.fps:.1f}")
        painter.end()

    def game_loop(self):
        speed_factor = self.sim_speed
        steps = 1
        if speed_factor > 2.0:
            steps = int(speed_factor)
            speed_factor /= steps
        dt = 0.016 * speed_factor

        if self.temp_kev > 0.1:
            R0, a, k, d = 6.2, 2.0, 1.7, 0.33

            # Atualiza Plasma
            for _ in range(steps):
                for p in self.particles:
                    p.update(dt, R0, a, k, d, self.temp_kev)

            # --- ATUALIZA NÊUTRONS ---
            if self.temp_kev > 2.0:
                spawn_chance = (self.temp_kev - 2.0) / 20.0
                for _ in range(3):
                    if random.random() < spawn_chance:
                        self.neutrons.append(NeutronProjectile(R0, k))

            for n in self.neutrons:
                n.update()
            self.neutrons = [n for n in self.neutrons if not n.is_dead()]

        self.update()

    def set_plasma_state(self, temp, density):
        self.temp_kev = temp
        self.density = density

    def set_simulation_speed(self, val):
        self.sim_speed = (val / 100.0) * 2.0

    def set_cutaway(self, active):
        self.cutaway = active
        self.update()

    def mousePressEvent(self, e):
        self.last_mouse = e.position().toPoint()

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.MouseButton.LeftButton:
            curr = e.position().toPoint()
            dx = curr.x() - self.last_mouse.x()
            dy = curr.y() - self.last_mouse.y()
            self.cam_rot.setX(self.cam_rot.x() + dy * 0.4)
            self.cam_rot.setY(self.cam_rot.y() + dx * 0.4)
            self.last_mouse = curr
            self.update()

    def wheelEvent(self, e):
        d = e.angleDelta().y() / 120
        self.cam_dist = max(10.0, min(150.0, self.cam_dist - d * 2.0))
        self.update()