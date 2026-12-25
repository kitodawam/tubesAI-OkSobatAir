# Evaluasi clustering

K-Means dilatih dengan **k=3** pada lima parameter yang distandardisasi memakai statistik data latih. Data uji kemudian ditransformasi dengan scaler yang sama dan ditempatkan ke centroid latih terdekat. Split latih 1951–2006 dan uji 2007–2020. Silhouette dihitung dari sampel deterministik hingga 1.000 baris per split.

| Split | Jumlah baris | Inertia | Silhouette (sampel) | Davies-Bouldin |
|---|---:|---:|---:|---:|
| Latih | 19.961 | 58.085,80 | 0,2660 | 1,3089 |
| Uji | 5.114 | 14.428,77 | 0,3254 | 1,3249 |

Silhouette makin mendekati 1 jika titik lebih rapat di cluster sendiri dan lebih jauh dari cluster lain; nilai sekitar 0,27–0,33 menunjukkan pemisahan terbatas/moderat, bukan cluster yang sepenuhnya terpisah. Davies-Bouldin lebih kecil biasanya lebih baik. Inertia bergantung pada jumlah baris sehingga angka train dan test tidak dibandingkan langsung.

Jumlah cluster 3 dipilih sebagai rancangan awal, bukan hasil pencarian parameter terbaik. Cluster adalah kelompok matematis; untuk menamai kondisi seperti rendah/normal/tinggi, periksa `clustering_centers.csv` dan distribusi setiap fitur. Evaluasi ini bersifat internal karena tidak tersedia label kelas benar.
