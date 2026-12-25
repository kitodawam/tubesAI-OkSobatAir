"""Train and evaluate K-Means on daily hydrometeorological conditions (stdlib only)."""
import csv
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
FEATURES = ["water_level_obs", "discharge_vol_obs", "precipitation_mean", "temperature_mean", "humidity_mean"]
K = 3
SEED = 42


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return [{k: (float(v) if k != "date" else v) for k, v in r.items()} for r in csv.DictReader(f)]


def dist2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def nearest(x, centers):
    return min(range(len(centers)), key=lambda j: dist2(x, centers[j]))


def kmeans(points):
    rng = random.Random(SEED)
    centers = [points[rng.randrange(len(points))][:]]
    while len(centers) < K:
        ds = [min(dist2(x, c) for c in centers) for x in points]
        total = sum(ds)
        if total == 0:
            centers.append(points[len(centers)][:]); continue
        mark = rng.random() * total
        acc = 0.0
        for x, d in zip(points, ds):
            acc += d
            if acc >= mark:
                centers.append(x[:]); break
    for _ in range(100):
        groups = [[] for _ in centers]
        for x in points:
            groups[nearest(x, centers)].append(x)
        new = []
        for j, group in enumerate(groups):
            if group:
                new.append([sum(x[d] for x in group) / len(group) for d in range(len(FEATURES))])
            else:
                new.append(max(points, key=lambda x: min(dist2(x, c) for c in centers))[:])
        if max(dist2(a, b) for a, b in zip(new, centers)) < 1e-12:
            centers = new; break
        centers = new
    labels = [nearest(x, centers) for x in points]
    inertia = sum(dist2(x, centers[label]) for x, label in zip(points, labels))
    return centers, labels, inertia


def silhouette_sample(points, labels, max_n=1000):
    rng = random.Random(SEED)
    ids = list(range(len(points)))
    if len(ids) > max_n:
        ids = sorted(rng.sample(ids, max_n))
    sample = [points[i] for i in ids]
    labs = [labels[i] for i in ids]
    unique = sorted(set(labs))
    if len(unique) < 2:
        return float("nan")
    total = 0.0
    for i, x in enumerate(sample):
        own = [j for j, lab in enumerate(labs) if lab == labs[i] and j != i]
        if not own:
            continue
        a = sum(math.sqrt(dist2(x, sample[j])) for j in own) / len(own)
        b = min(sum(math.sqrt(dist2(x, sample[j])) for j, lab in enumerate(labs) if lab == c)
                / sum(lab == c for lab in labs) for c in unique if c != labs[i])
        total += (b - a) / max(a, b) if max(a, b) else 0.0
    return total / len(sample)


def db_index(points, labels, centers):
    s = []
    for c in range(K):
        group = [x for x, lab in zip(points, labels) if lab == c]
        s.append(sum(math.sqrt(dist2(x, centers[c])) for x in group) / len(group) if group else 0.0)
    vals = []
    for i in range(K):
        vals.append(max((s[i] + s[j]) / math.sqrt(dist2(centers[i], centers[j]))
                        for j in range(K) if j != i))
    return sum(vals) / K


def main():
    train_rows, test_rows = read_rows("clustering_train.csv"), read_rows("clustering_test.csv")
    means = [sum(r[f] for r in train_rows) / len(train_rows) for f in FEATURES]
    scales = [math.sqrt(sum((r[f] - means[j]) ** 2 for r in train_rows) / len(train_rows)) or 1.0
              for j, f in enumerate(FEATURES)]
    def transform(rows):
        return [[(r[f] - means[j]) / scales[j] for j, f in enumerate(FEATURES)] for r in rows]
    x_train, x_test = transform(train_rows), transform(test_rows)
    centers, labels_train, inertia_train = kmeans(x_train)
    labels_test = [nearest(x, centers) for x in x_test]
    inertia_test = sum(dist2(x, centers[l]) for x, l in zip(x_test, labels_test))
    metrics = [
        {"split": "train", "n": len(x_train), "k": K, "inertia": inertia_train,
         "silhouette_sample_1000": silhouette_sample(x_train, labels_train),
         "davies_bouldin": db_index(x_train, labels_train, centers)},
        {"split": "test", "n": len(x_test), "k": K, "inertia": inertia_test,
         "silhouette_sample_1000": silhouette_sample(x_test, labels_test),
         "davies_bouldin": db_index(x_test, labels_test, centers)},
    ]
    with (HERE / "clustering_metrics.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics[0])); w.writeheader(); w.writerows(metrics)
    with (HERE / "clustering_test_assignments.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "cluster"]); w.writeheader()
        w.writerows({"date": r["date"], "cluster": lab} for r, lab in zip(test_rows, labels_test))
    with (HERE / "clustering_centers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cluster"] + FEATURES); w.writeheader()
        for c, center in enumerate(centers):
            w.writerow({"cluster": c, **{FEATURES[j]: center[j] * scales[j] + means[j] for j in range(len(FEATURES))}})
    model = {"method": "K-Means", "k": K, "features": FEATURES,
             "feature_means": means, "feature_scales": scales,
             "centers_standardized": centers,
             "note": "Fit on clustering_train.csv only; test rows assigned to nearest training centroid."}
    (HERE / "clustering_model.json").write_text(json.dumps(model, indent=2), encoding="utf-8")
    print("Clustering metrics:", metrics)


if __name__ == "__main__":
    main()
