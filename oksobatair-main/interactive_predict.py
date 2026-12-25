"""Prompt for daily observations and show regression estimate plus K-Means cluster."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    reg = json.loads((HERE / "regression_model.json").read_text(encoding="utf-8"))
    clu = json.loads((HERE / "clustering_model.json").read_text(encoding="utf-8"))
    print("Input kondisi satu hari. Gunakan titik untuk desimal (contoh 2.5).")
    values = {}
    prompts = {
        "discharge_vol_obs": "Debit sungai (discharge_vol_obs)",
        "precipitation_mean": "Curah hujan rata-rata (precipitation_mean)",
        "temperature_mean": "Temperatur rata-rata (temperature_mean)",
        "humidity_mean": "Kelembapan rata-rata (humidity_mean)",
    }
    try:
        for key, label in prompts.items():
            values[key] = float(input(f"{label}: ").strip())
    except ValueError:
        raise SystemExit("Input harus berupa angka. Jalankan ulang skrip dan coba lagi.")

    # Regression estimate, using the training scaler and coefficients.
    standardized = [(values[f] - reg["feature_means"][i]) / reg["feature_scales"][i]
                    for i, f in enumerate(reg["features"])]
    coeff = reg["coefficients_intercept_then_standardized_features"]
    estimate = coeff[0] + sum(c * x for c, x in zip(coeff[1:], standardized))

    # Use the estimated water level plus the four provided observations for clustering.
    raw_cluster = {
        "water_level_obs": estimate,
        "discharge_vol_obs": values["discharge_vol_obs"],
        "precipitation_mean": values["precipitation_mean"],
        "temperature_mean": values["temperature_mean"],
        "humidity_mean": values["humidity_mean"],
    }
    x = [(raw_cluster[f] - clu["feature_means"][i]) / clu["feature_scales"][i]
         for i, f in enumerate(clu["features"])]
    distances = [sum((a - b) ** 2 for a, b in zip(x, center))
                 for center in clu["centers_standardized"]]
    cluster_id = min(range(len(distances)), key=distances.__getitem__)
    print(f"\nEstimasi water_level_obs: {estimate:.4f} (satuan sumber belum terverifikasi)")
    print(f"Cluster kondisi: {cluster_id} dari K={clu['k']}")
    print("Cluster adalah ID matematis; lihat clustering_centers.csv untuk karakteristik pusat cluster.")
    print("Catatan: regresi ini mengestimasi hari yang sama, bukan hari berikutnya.")


if __name__ == "__main__":
    main()
