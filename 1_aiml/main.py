"""Linear regression from scratch with gradient descent. Run: python main.py [file.csv]"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, Ridge


# Read the CSV: every column is a feature except the last, which is the target
def load(f):
    d = np.genfromtxt(f, delimiter=",", skip_header=1)
    if d.ndim != 2 or d.shape[1] < 2 or len(d) < 10:
        raise ValueError("need at least 10 rows and 2 numeric columns")
    if not np.isfinite(d).all():
        raise ValueError("file has missing or non-numeric values")
    return d[:, :-1], d[:, -1]


# Rescale to mean 0 and variance 1, using the training rows' mean m and spread s
def scale(x, m, s):
    if (s == 0).any():
        raise ValueError("a feature is constant, so it cannot be scaled")
    return (x - m) / s


# Gradient descent: a = learning rate, n = steps, l = L2 penalty. Returns weights, bias, losses
def train(x, y, a, n=300, l=0.0):
    if a <= 0 or n < 1 or l < 0:
        raise ValueError("need learning rate > 0, steps >= 1, L2 >= 0")
    w, b, h = np.zeros(x.shape[1]), 0.0, []
    for i in range(n):
        e = x @ w + b - y                       # error = prediction - truth
        h.append(np.mean(e ** 2) + l * w @ w)   # loss = MSE + L2 penalty
        if h[-1] > 1e12:                        # stop before the numbers overflow
            print(f"  lr={a}: diverged at step {i}")
            break
        w = w - a * (2 * x.T @ e / len(y) + 2 * l * w)
        b = b - a * 2 * e.mean()
    return w, b, h


# Error scores on data the model has not seen
def score(x, y, w, b):
    e = x @ w + b - y
    r = 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return f"MSE={np.mean(e ** 2):.2f}  RMSE={np.mean(e ** 2) ** 0.5:.2f}  MAE={abs(e).mean():.2f}  R2={r:.4f}"


# Loss curves: learning rates on the left, scaled vs unscaled on the right
def plot_loss(p, q):
    f, g = plt.subplots(1, 2, figsize=(12, 4.5))
    for k, t, d in zip(g, ["Scaled data, different learning rates", "Scaled vs unscaled features"], [p, q]):
        for n, h in d.items():
            k.plot(h, label=n)
        k.set(title=t, xlabel="Step", ylabel="Loss (MSE, log scale)", yscale="log")
        k.legend()
    f.text(0.5, 0.01, "Too small is slow, too large explodes. Unscaled data needs a tiny rate and still lags.", ha="center")
    f.tight_layout(rect=(0, 0.05, 1, 1))
    f.savefig("loss.png", dpi=130)


# Learned line (other features held at their average) and predicted vs actual
def plot_fit(x, y, z, w, b, t):
    f, g = plt.subplots(1, 2, figsize=(12, 4.5))
    o = np.argsort(x[:, 0])
    g[0].scatter(x[:, 0], y, s=18, label="Test houses")
    g[0].plot(x[o, 0], z[o, 0] * w[0] + b, "r", label="Learned line (average age)")
    g[0].set(title="Price vs size", xlabel="Size", ylabel="Price")
    g[1].scatter(y, z @ w + b, s=18, label="Test houses")
    g[1].plot([y.min(), y.max()], [y.min(), y.max()], "r--", label="Perfect prediction")
    g[1].set(title="Predicted vs actual", xlabel="Actual price", ylabel="Predicted price")
    for k in g:
        k.legend()
    f.text(0.5, 0.01, "Test set: " + t, ha="center")
    f.tight_layout(rect=(0, 0.05, 1, 1))
    f.savefig("fit.png", dpi=130)


# Split 80/20, run the experiments, compare with scikit-learn
def main(f):
    x, y = load(f)
    i = np.random.default_rng(1).permutation(len(y))
    c = int(0.8 * len(y))
    u, v, p, q = x[i[:c]], x[i[c:]], y[i[:c]], y[i[c:]]
    m, s = u.mean(0), u.std(0)
    a, b = scale(u, m, s), scale(v, m, s)
    print("Learning rates on scaled data:")
    r = {k: train(a, p, k) for k in (0.001, 0.1, 1.1)}
    print("Unscaled data:")
    o = {k: train(u, p, k) for k in (0.1, 0.00005)}
    plot_loss({f"lr={k}": r[k][2] for k in r},
              {"scaled, lr=0.1": r[0.1][2], "unscaled, lr=0.1": o[0.1][2], "unscaled, lr=0.00005": o[0.00005][2]})
    for n, d in [("scaled", r), ("unscaled", o)]:
        for k in d:
            print(f"  {n} lr={k}: loss {d[k][2][0]:.4g} -> {d[k][2][-1]:.4g} in {len(d[k][2])} steps")
    w, z, _ = r[0.1]
    t = score(b, q, w, z)
    plot_fit(v, q, b, w, z, t)
    k = LinearRegression().fit(a, p)
    print("Test:", t)
    print("Mine    w, b =", w.round(4), round(z, 4))
    print("sklearn w, b =", k.coef_.round(4), round(k.intercept_, 4))
    w, z, _ = train(a, p, 0.1, l=0.1)
    k = Ridge(alpha=0.1 * len(p)).fit(a, p)
    print("L2=0.1  w, b =", w.round(4), round(z, 4), "|", score(b, q, w, z))
    print("Ridge   w, b =", k.coef_.round(4), round(k.intercept_, 4))


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "data.csv")
    except FileNotFoundError as e:
        sys.exit(f"File not found: {e}. Run make_data.py first.")
    except (PermissionError, IsADirectoryError) as e:
        sys.exit(f"Cannot open file: {e}")
    except UnicodeDecodeError:
        sys.exit("The file is not plain text")
    except ValueError as e:
        sys.exit(f"Bad data: {e}")
