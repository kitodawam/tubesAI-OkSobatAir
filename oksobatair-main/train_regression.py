"""Train and evaluate same-day water-level regression using only stdlib."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEATURES = ["discharge_vol_obs", "precipitation_mean", "temperature_mean", "humidity_mean"]
TARGET = "water_level_obs"


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return [{k: (float(v) if k != "date" else v) for k, v in r.items()} for r in csv.DictReader(f)]


def solve(a, b):
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        if abs(m[c][c]) < 1e-12:
            raise ValueError("Regression matrix is singular")
        q = m[c][c]
        m[c] = [v / q for v in m[c]]
        for r in range(n):
            if r != c:
                q = m[r][c]
                m[r] = [m[r][j] - q * m[c][j] for j in range(n + 1)]
    return [m[i][-1] for i in range(n)]


def metrics(actual, pred):
    n = len(actual)
    mae = sum(abs(y - p) for y, p in zip(actual, pred)) / n
    rmse = math.sqrt(sum((y - p) ** 2 for y, p in zip(actual, pred)) / n)
    mean = sum(actual) / n
    ss_tot = sum((y - mean) ** 2 for y in actual)
    ss_res = sum((y - p) ** 2 for y, p in zip(actual, pred))
    r2 = 1 - ss_res / ss_tot if ss_tot else float("nan")
    return {"n": n, "r2": r2, "mae": mae, "rmse": rmse}


def main():
    train, test = read_rows("regression_train.csv"), read_rows("regression_test.csv")
    means = [sum(r[k] for r in train) / len(train) for k in FEATURES]
    scales = [math.sqrt(sum((r[k] - means[j]) ** 2 for r in train) / len(train)) or 1.0
              for j, k in enumerate(FEATURES)]
    def vector(r):
        return [1.0] + [(r[k] - means[j]) / scales[j] for j, k in enumerate(FEATURES)]
    xs = [vector(r) for r in train]
    ys = [r[TARGET] for r in train]
    p = len(xs[0])
    xtx = [[sum(x[i] * x[j] for x in xs) for j in range(p)] for i in range(p)]
    xty = [sum(x[i] * y for x, y in zip(xs, ys)) for i in range(p)]
    coef = solve(xtx, xty)
    def predict(rows):
        return [sum(a * b for a, b in zip(vector(r), coef)) for r in rows]
    train_pred, test_pred = predict(train), predict(test)
    rows = [{"split": s, **metrics([r[TARGET] for r in rs], pr)}
            for s, rs, pr in (("train", train, train_pred), ("test", test, test_pred))]
    with (HERE / "regression_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["split", "n", "r2", "mae", "rmse"])
        w.writeheader(); w.writerows(rows)
    with (HERE / "regression_test_predictions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "actual_water_level", "predicted_water_level", "error"])
        w.writeheader()
        for r, pr in zip(test, test_pred):
            w.writerow({"date": r["date"], "actual_water_level": r[TARGET],
                        "predicted_water_level": pr, "error": r[TARGET] - pr})
    model = {"method": "ordinary least squares; predictors standardized using training data",
             "features": FEATURES, "target": TARGET, "feature_means": means,
             "feature_scales": scales, "coefficients_intercept_then_standardized_features": coef}
    (HERE / "regression_model.json").write_text(json.dumps(model, indent=2), encoding="utf-8")
    print("Regression metrics:", rows)


if __name__ == "__main__":
    main()
