"""
Arquivo: control/pid.py
Descrição: Controlador PID simples.
"""


class PIDController:
    def __init__(self, Kp, Ki, Kd, setpoint, output_limits):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint
        self.min_out, self.max_out = output_limits

        self.integral = 0.0
        self.prev_error = 0.0

    def update(self, measurement, dt):
        error = self.setpoint - measurement

        self.integral += error * dt
        derivative = (error - self.prev_error) / dt if dt > 0 else 0

        output = (self.Kp * error) + (self.Ki * self.integral) + (self.Kd * derivative)

        self.prev_error = error

        # Saturação
        output = max(self.min_out, min(self.max_out, output))
        return output