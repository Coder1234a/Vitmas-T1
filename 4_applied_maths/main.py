"""Predator-prey (Lotka-Volterra) model with RK4. Run: python main.py [dt]"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A, B, C, D = 0.5, 0.02, 0.3, 0.01  # alpha, beta, gamma, delta


# The two equations: rate of change of prey x and predators y
def f(s):
    x, y = s
    return np.array([A * x - B * x * y, D * x * y - C * y])


# One Euler step: follow the slope at the start
def euler(s, h):
    return s + h * f(s)


# One RK4 step: weighted average of four slopes
def rk4(s, h):
    a = f(s)
    b = f(s + h * a / 2)
    c = f(s + h * b / 2)
    d = f(s + h * c)
    return s + h * (a + 2 * b + 2 * c + d) / 6


# Repeat a step function g from t=0 to t=T
def solve(g, x, y, T, h):
    if x <= 0 or y <= 0:
        raise ValueError("starting populations must be above 0")
    if not 0 < h <= T:
        raise ValueError("dt must be above 0 and no larger than the total time")
    n = round(T / h)
    if n > 10 ** 6:
        raise ValueError("dt is too small: over a million steps")
    if abs(n * h - T) > 1e-9 * T:
        raise ValueError(f"dt must divide {T} exactly")
    s = np.empty((n + 1, 2))
    s[0] = x, y
    for i in range(n):
        s[i + 1] = g(s[i], h)
        if not np.isfinite(s[i + 1]).all() or (s[i + 1] <= 0).any():
            raise ArithmeticError(f"solution broke at t={i * h:.2f}; use a smaller dt")
    return np.linspace(0, T, n + 1), s


# This quantity never changes in the exact solution, so its drift measures the error
def drift(s):
    x, y = s.T
    v = D * x - C * np.log(x) + B * y - A * np.log(y)
    return abs(v - v[0]).max()


# Population vs time, and the phase plot
def plot(t, s):
    x, y = s.T
    a, b = plt.subplots(figsize=(10, 4.5))
    b.plot(t, x, label="Prey")
    b.plot(t, y, label="Predators")
    b.set(title="Predator and prey populations over time", xlabel="Time", ylabel="Population", ylim=(0, 95))
    b.legend(loc="upper center", ncol=2)
    a.tight_layout()
    a.savefig("time.png", dpi=130)
    a, b = plt.subplots(figsize=(6, 5.5))
    b.plot(x, y, label="Path")
    b.plot(x[0], y[0], "go", label=f"Start ({x[0]:.0f}, {y[0]:.0f})")
    b.plot(C / D, A / B, "r*", ms=12, label=f"Equilibrium ({C / D:.0f}, {A / B:.0f})")
    b.set(title="Phase plot: predators vs prey", xlabel="Prey", ylabel="Predators")
    b.legend()
    a.tight_layout()
    a.savefig("phase.png", dpi=130)


# Solve with both methods, print the numbers, draw the graphs
def main(h):
    t, s = solve(rk4, 40, 9, 100, h)
    x, y = s.T
    p = [i for i in range(1, len(x) - 1) if x[i - 1] < x[i] >= x[i + 1]]
    print(f"Prey      min {x.min():.2f}  max {x.max():.2f}")
    print(f"Predators min {y.min():.2f}  max {y.max():.2f}")
    if len(p) > 1:
        print(f"Cycle length {np.diff(t[p]).mean():.2f}")
    print(f"RK4 drift   {drift(s):.2e}")
    print(f"Euler drift {drift(solve(euler, 40, 9, 100, h)[1]):.2e}")
    plot(t, s)


if __name__ == "__main__":
    try:
        main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.01)
    except ValueError as e:
        sys.exit(f"Bad input: {e}")
    except ArithmeticError as e:
        sys.exit(f"Calculation failed: {e}")
    except PermissionError as e:
        sys.exit(f"Cannot save graph: {e}")
