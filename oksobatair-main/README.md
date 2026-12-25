# Prediksi ketinggian air — CAMELS_DE DE110000

Repositori demo untuk membandingkan regresi dan clustering pada satu stasiun CAMELS_DE.

## Isi folder

- `CAMELS_DE_hydromet_timeseries_DE110000.csv`: salinan raw dataset.
- `regression_train.csv`, `regression_test.csv`: baris complete-case; target `water_level_obs`, input debit dan parameter cuaca hari yang sama.
- `clustering_train.csv`, `clustering_test.csv`: parameter harian untuk K-Means.
- `train_regression.py`, `train_clustering.py`: skrip training dan evaluasi (Python standard library).
- `interactive_predict.py`: input empat parameter, lalu menampilkan estimasi regresi dan ID cluster.
- `*_evaluation.md`, `*_metrics.csv`: overview evaluasi yang dihasilkan dari training.
- `regression_model.json`, `clustering_model.json`: model hasil training yang dibaca skrip interaktif.
- `regression_test_predictions.csv`, `clustering_test_assignments.csv`: prediksi/assignment pada test set.

## Menjalankan lokal

Dari folder ini:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python train_regression.py
python train_clustering.py
python interactive_predict.py
```

Training hanya memakai pustaka standar Python. Setelah mengubah skrip atau data, jalankan ulang dua skrip training sebelum menjalankan demo interaktif.

## Membuka di Google Colab

Cara cepat: setelah folder ini diunggah ke GitHub sebagai repo publik, buka `Colab_start_here.ipynb` di GitHub, lalu pilih **Open in Colab** jika tombol tersedia. Alternatifnya, di Colab pilih **File > Open notebook > GitHub**, cari repo Anda, lalu pilih notebook. Notebook demo dapat memuat file dari GitHub atau clone repo. Notebook tidak memerlukan GPU.

## Catatan metode dan interpretasi

Regresi saat ini mengestimasi `water_level_obs` pada hari yang sama dari `discharge_vol_obs`, `precipitation_mean`, `temperature_mean`, dan `humidity_mean`; ini bukan ramalan hari berikutnya. Clustering menggunakan lima parameter harian, K-Means k=3. ID cluster adalah label matematis; lihat `clustering_centers.csv` untuk karakteristik cluster. Satuan variabel tidak dijelaskan di header sumber dan perlu diverifikasi sebelum menyebut satuan pada laporan.

Dataset disaring dengan complete-case untuk lima kolom model: baris dengan nilai kosong pada kolom tersebut dikeluarkan. Data dibagi kronologis: train sampai 2006-12-31, test mulai 2007-01-01. Evaluasi test bukan validasi silang.

## Sumber dan hak redistribusi

Raw dataset disalin dari file yang tersedia pada workspace dengan nama `CAMELS_DE_hydromet_timeseries_DE110000.csv`. Informasi URL sumber, publikasi, sitasi bibliografis, dan lisensi redistribusi tidak tersedia dalam file lokal yang diberikan. **Lengkapi metadata sumber dan pastikan lisensinya mengizinkan redistribusi sebelum menjadikan repo publik.** Jangan menganggap file ini bebas lisensi hanya karena tersedia secara publik.
