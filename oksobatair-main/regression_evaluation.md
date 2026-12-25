# Evaluasi regresi

**Tugas model:** mengestimasi `water_level_obs` pada tanggal yang sama menggunakan `discharge_vol_obs`, `precipitation_mean`, `temperature_mean`, dan `humidity_mean` pada tanggal tersebut. Data latih mencakup 1951–2006; data uji 2007–2020. Baris yang tidak lengkap pada parameter terpilih telah dikeluarkan.

| Split | Jumlah baris | R² | MAE | RMSE |
|---|---:|---:|---:|---:|
| Latih | 19.961 | 0.6683 | 19.5800 | 24.3168 |
| Uji | 5.114 | 0.7201 | 17.5973 | 20.8408 |

R² menunjukkan proporsi variasi target yang dijelaskan model pada split tersebut. MAE adalah rata-rata besar kesalahan absolut, sedangkan RMSE memberi penalti lebih besar pada kesalahan besar. MAE dan RMSE memakai satuan yang sama dengan `water_level_obs`; satuan belum diverifikasi dari metadata sumber.

Skor uji lebih tinggi daripada skor latih. Ini mungkin mencerminkan perbedaan distribusi antarperiode; jangan menyimpulkan model akan punya performa yang sama di semua kondisi. Karena input berasal dari tanggal yang sama dengan target, hasil ini adalah estimasi same-day, bukan prakiraan tinggi air esok hari. Model adalah regresi linear OLS dan belum dibandingkan dengan baseline.
