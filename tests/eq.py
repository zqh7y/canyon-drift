# drift equilibria of the game's car model: for a speed v, slip s and radius R find steering + wheel spin
import numpy as np
from scipy.optimize import least_squares
g, mu, lf, lr, h, iz, B, C, vEps, power, drag, roll = 420, 1, 18, 18, 9, 360, 13, 1.3, 45, 200000, 0.0006, 12
L = lf + lr
def tyre(x): v = np.sin(C * np.arctan(B * abs(x))); return -v if x < 0 else v
def front(u, vl, w, d, fz):
    vy = vl + w * lf; cd, sd = np.cos(d), np.sin(d)
    ul = u * cd + vy * sd; vt = vy * cd - u * sd
    fy = -mu * fz * tyre(np.arctan(vt / max(abs(ul), vEps)))
    return -fy * sd, fy * cd
def rear(u, vl, w, spin, fz):
    sx, sy, vw = -spin, vl - w * lr, u + spin
    den = max(abs(u), abs(vw), vEps); sl = np.hypot(sx, sy); sig = sl / den
    k = mu * fz * tyre(sig) / sig if sig > 1e-5 else mu * fz * B * C
    return -k * sx / den, -k * sy / den
def deriv(u, vl, w, d, spin, ax=0.0):
    v = np.hypot(u, vl)
    fzf = (g * lr - ax * h) / L; fzr = (g * lf + ax * h) / L
    fx1, fy1 = front(u, vl, w, d, fzf); fx2, fy2 = rear(u, vl, w, spin, fzr)
    dr = roll + drag * v * v
    Fx = fx1 + fx2 - dr * u / v; Fy = fy1 + fy2 - dr * vl / v
    return Fx + w * vl, Fy - w * u, (lf * fy1 - lr * fy2) / iz, Fx
def solve(v, s, R, guess=(-0.5, 150)):
    u, vl, w = v * np.cos(s), -v * np.sin(s), v / R
    def res(p):
        d, spin = p
        du, dvl, dw, Fx = deriv(u, vl, w, d, spin, 0)
        phi = np.arctan2(vl + w * lf, u)
        if abs(d - phi) > 0.3: return [10, 10]
        return [dvl / 50, dw / 2]     # lateral + yaw balance (speed may drift)
    best = None
    for dg in np.linspace(-1.1, 1.1, 12):
        for sg in [0, 60, 150, 300, 500, 800]:
            r = least_squares(res, [dg, sg], bounds=([-1.15, -u], [1.15, 1100]))
            if best is None or r.cost < best.cost: best = r
    d, spin = best.x
    du, dvl, dw, Fx = deriv(u, vl, w, d, spin)
    fx2, fy2 = rear(u, vl, w, spin, (g * lf) / L)
    pw = fx2 * (u + spin)
    return d, spin, best.cost, du, pw
for v in [150, 220, 300]:
    for s in [0.35, 0.55, 0.75, 0.9]:
        for R in [120, 160, 250, 400]:
            d, spin, c, du, pw = solve(v, s, R)
            ok = 'OK ' if c < 1e-4 else 'NO '
            print(f"{ok} v{v} s{np.degrees(s):3.0f} R{R:4d}  steer {np.degrees(d):6.1f}  spin {spin:6.0f}  speed change {du:7.1f}/s  power {pw:7.0f}  {'(power short)' if pw > power else ''}")
