# Linear Regression From Scratch

Predicts house price from size and age using gradient descent in NumPy. scikit-learn is used only to check the answer.

```
python make_data.py   # makes data.csv (200 synthetic houses)
python main.py        # trains, prints results, saves loss.png and fit.png
```

## Maths

- Prediction: `y' = Xw + b`
- Loss: `MSE = mean((y' - y)^2)`
- Gradients: `dw = 2 X^T (y' - y) / n` and `db = 2 mean(y' - y)`
- Update: `w = w - lr * dw` and `b = b - lr * db`

## Results

![loss](loss.png)

| Run | Loss after training |
|---|---|
| Scaled, lr 0.001 (too small) | 48,560 after 300 steps, still falling |
| Scaled, lr 0.1 (good) | 391.9, flat after about 25 steps |
| Scaled, lr 1.1 (too large) | Diverged, stopped at step 29 |
| Unscaled, lr 0.1 | Diverged, stopped at step 1 |
| Unscaled, lr 0.00005 | 604.3 after 300 steps |

**Why scaling matters:** size goes up to 200 and age only up to 40, so the loss surface is a long, narrow valley. The rate must be tiny to stay stable along size, which makes age and the bias learn very slowly. After scaling, one rate suits every weight.

![fit](fit.png)

**Test set (40 unseen houses):** RMSE 19.81, MAE 16.55, R2 0.984. The data was made with random noise of spread 20, so an RMSE near 20 is about the best possible.

**scikit-learn check:** weights and bias match to 4 decimals: `[152.3073, -21.8631]` and `368.7084`.

**L2 penalty (0.1):** the weights shrink and test RMSE rises to 22.52. With 2 useful features and 160 rows there is no overfitting to fix, so the penalty only adds bias. It also matches scikit-learn's `Ridge`. `Ridge` adds up errors instead of averaging them, so its alpha is 0.1 x 160.

## Edge cases handled

- A diverging run stops when loss passes 1e12, before numbers overflow.
- Scaling uses the training rows' mean and spread only, so no test information leaks in.
- Constant features, missing values, too few rows, and missing or unreadable files give a clear message.
