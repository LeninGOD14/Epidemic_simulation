import numpy as np
from scipy.interpolate import CubicSpline

class EpidemicSimulation:
    def __init__(self, beta, gamma, S0, I0, R0, T, dt=1):
        self.beta = beta
        self.gamma = gamma
        self.S0 = S0
        self.I0 = I0
        self.R0 = R0
        self.T = T
        self.dt = dt
        self.time_points = np.arange(0, T+1, dt)  # Puntos de tiempo

    # Método de Euler
    def euler_method(self):
        S, I, R = [self.S0], [self.I0], [self.R0]
        for t in range(self.T):
            dS = -self.beta * S[-1] * I[-1]
            dI = self.beta * S[-1] * I[-1] - self.gamma * I[-1]
            dR = self.gamma * I[-1]

            S_new = S[-1] + dS * self.dt
            I_new = I[-1] + dI * self.dt
            R_new = R[-1] + dR * self.dt

            S.append(S_new)
            I.append(I_new)
            R.append(R_new)

        return S, I, R

    # Método de Taylor (de segundo orden)
    def taylor_method(self):
        S, I, R = [self.S0], [self.I0], [self.R0]
        for t in range(self.T):
            dS = -self.beta * S[-1] * I[-1]
            dI = self.beta * S[-1] * I[-1] - self.gamma * I[-1]
            dR = self.gamma * I[-1]

            d2S = -self.beta * (dI * S[-1] + I[-1] * dS)
            d2I = self.beta * (dS * I[-1] + S[-1] * dI) - self.gamma * dI
            d2R = self.gamma * dI

            S_new = S[-1] + dS * self.dt + 0.5 * d2S * self.dt**2
            I_new = I[-1] + dI * self.dt + 0.5 * d2I * self.dt**2
            R_new = R[-1] + dR * self.dt + 0.5 * d2R * self.dt**2

            S.append(S_new)
            I.append(I_new)
            R.append(R_new)

        return S, I, R

    # Método de Splines
    def splines_method(self):
        S, I, R = [self.S0], [self.I0], [self.R0]
        for t in range(self.T):
            dS = -self.beta * S[-1] * I[-1]
            dI = self.beta * S[-1] * I[-1] - self.gamma * I[-1]
            dR = self.gamma * I[-1]

            S_new = S[-1] + dS * self.dt
            I_new = I[-1] + dI * self.dt
            R_new = R[-1] + dR * self.dt

            S.append(S_new)
            I.append(I_new)
            R.append(R_new)

        # Interpolación usando splines cúbicos (CubicSpline)
        cs_S = CubicSpline(self.time_points, S)
        cs_I = CubicSpline(self.time_points, I)
        cs_R = CubicSpline(self.time_points, R)
        
        # Devolvemos los valores interpolados para S, I y R
        S_interp = cs_S(self.time_points)
        I_interp = cs_I(self.time_points)
        R_interp = cs_R(self.time_points)

        return S_interp, I_interp, R_interp
