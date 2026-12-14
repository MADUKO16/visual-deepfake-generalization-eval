# Evaluasi generalisasi detektor deepfake visual

**Tahap 1C · Rancangan penelitian.** Repositori ini memuat protokol, pemetaan awal metode, kartu calon detektor, templat pencatatan, dan pemeriksa konsistensi. Angka sampel merupakan target sebelum seleksi. Izin akses, isi arsip, bobot, kompatibilitas perangkat lunak, dan hasil pengujian belum diverifikasi. Skrip inferensi dan analisis hasil belum tersedia.

## Pemeriksaan tanpa data penelitian

Dari direktori utama repositori, perintah berikut hanya memerlukan Python dan PyYAML. Python 3.10 merupakan versi sasaran. Pemeriksa tidak mengakses jaringan, mengunduh berkas, membaca video, memuat bobot, ataupun menghitung kinerja detektor.

~~~sh
python -B scripts/check_protocol.py
~~~

[Pemeriksa](scripts/check_protocol.py) mencocokkan [konfigurasi](configs/experiment_config.yaml), [kartu model](configs/model_cards.json), [matriks metode](configs/method_map.csv), dan [templat kosong](manifests/README.md). Jika ditemukan ketidaksesuaian, proses berakhir dengan kode keluar selain nol. Pemeriksaan ini tidak membuktikan keterpisahan data atau kebenaran riwayat pelatihan.

[requirements.txt](requirements.txt) memuat rentang versi pustaka dasar. [requirements-inference.txt](requirements-inference.txt) menambahkan PyTorch, torchvision, dan OpenCV untuk rencana inferensi. FFmpeg merupakan perangkat lunak terpisah. Versi akhir, varian CPU atau GPU, CUDA, dan dependensi khusus setiap model dicatat setelah kompatibilitas diperiksa. Pemasangan lingkungan inferensi tidak diperlukan untuk memeriksa protokol.

## Rancangan pengujian

Evaluasi mengadaptasi daftar uji [Celeb-DF++](https://github.com/OUC-VAS/Celeb-DF-PP) dari [Li dkk. (2025), Tabel II](https://arxiv.org/abs/2507.18015v1). Riwayat pelatihan detektor mengacu pada [Yan dkk. (2024), Tabel 2–4 dan lampiran hlm. 23](https://proceedings.neurips.cc/paper_files/paper/2024/file/34239f60eca7ce9bee5280aaf81362d8-Paper-Datasets_and_Benchmarks_Track.pdf) dan [dokumentasi bobot DF40](https://github.com/YZY-stack/DF40/blob/main/README.md). Perbedaan bobot membatasi perbandingan langsung dengan skor GF-eval yang diterbitkan Li dkk.

| Kode | Detektor | Cakupan pelatihan yang didokumentasikan | Peran |
| --- | --- | --- | --- |
| A1 | Xception | FSAll_ff, kelompok pertukaran wajah pada FaceForensics++ | Calon detektor utama |
| A2 | CLIP | FSAll_ff, cakupan yang sama dengan A1 | Calon detektor utama |
| B1 | Xception | SimSwap pada FaceForensics++ | Cadangan terpisah, di luar peringkat A1 dan A2 |

Status *seen* diberikan jika metode dipakai untuk melatih atau menyetel detektor. Status *unseen* memerlukan riwayat lengkap yang menunjukkan metode tersebut tidak digunakan. Prapelatihan umum CLIP dicatat terpisah. Status ditentukan per pasangan bobot dan metode. Pasangan dengan bukti yang belum lengkap dikeluarkan dari analisis utama.

Matriks memuat **66 pasangan** dari tiga bobot dan 22 metode. Metode induk Celeb-DF dikecualikan pada tiap bobot. Status *pending* menunjukkan bahwa pemetaan masih memerlukan verifikasi. Penggunaan B1 memerlukan rancangan tersendiri karena hanya SimSwap yang menjadi calon metode yang dikenal.

| Kelompok awal A1 dan A2 | Metode | Target video palsu per tingkat kualitas | Kegunaan |
| --- | --- | ---: | --- |
| FS *seen* | SimSwap, InSwapper, UniFace, MobileFaceSwap, BlendFace | 5 × 200 = 1.000 | Pembanding |
| FS *unseen* | GHOST, HifiFace | 2 × 200 = 400 | Perbandingan utama |
| FR *unseen* | 7 metode pemindahan gerak wajah | 7 × 200 = 1.400 | Perbandingan lintas kategori |
| TF *unseen* | 7 metode sintesis wajah berbicara | 7 × 300 = 2.100 | Perbandingan lintas kategori |

Setiap metode diuji terhadap kumpulan 178 video asli yang sama pada kualitas yang sesuai. Targetnya 4.900 video palsu dan 178 video asli atau **5.078 video per tingkat kualitas**. Keempat kelompok pada tiga tingkat kualitas menghasilkan **12 kondisi per detektor**. Tiga versi dari video yang sama merupakan pengukuran berulang. Kelompok FR dan TF tidak memiliki pembanding *seen* dalam kategorinya. Selisih lintas kategori tidak mengisolasi pengaruh paparan metode.

## Prosedur yang direncanakan

1. **Verifikasi bobot dan akses.** Periksa ketentuan penggunaan, versi, nilai SHA-256, metode pelatihan dan penyetelan, padanan nama, serta pemisahan video dan subjek. Tunda perbandingan yang belum dapat diverifikasi. Susun catatan sesuai [panduan manifest](manifests/README.md).
2. **Pilih sampel.** Pada data sasaran yang lolos seleksi, proporsi pelatihan, validasi, dan pengujian ialah 0%, 0%, dan 100%. Bobot tetap. Keluarkan duplikat, video rusak, label visual yang tidak diketahui, serta video yang berbagi sumber atau subjek dengan data pelatihan atau validasi. Metode manipulasi harus diketahui untuk video palsu utama.
3. **Siapkan pengukuran berulang.** Versi asli tidak diberi kompresi tambahan. Jika diperlukan dan diizinkan, c35 dan c45 dibuat secara terpisah dari berkas dasar dengan FFmpeg dan H.264. Pengaturan disamakan untuk kedua kelas. Versi dan opsi pengodean perlu dicatat.
4. **Tetapkan ambang.** Gunakan ambang resmi atau kalibrasi satu ambang per bobot pada data validasi sumber yang terpisah. Jika data kalibrasi terbatas atau tidak seimbang, gunakan validasi silang berstrata berdasarkan subjek, dengan lima lipatan jika kedua kelas terwakili di tiap lipatan. Tanpa ambang resmi atau data kalibrasi yang sah, hanya AUC yang dilaporkan.
5. **Tentukan skor video.** Tetapkan nilai awal pembangkit bilangan acak sebesar 42 untuk Python, NumPy, dan PyTorch. Pilih 32 indeks bingkai secara acak satu kali per video dan simpan indeks yang sama untuk ketiga kualitas dan kedua detektor. Skor ialah rata-rata probabilitas kelas palsu pada bingkai dengan wajah terdeteksi. Sedikitnya 16 dari 32 bingkai harus memenuhi kriteria. Catat alasan eksklusi dan batasi perbandingan pada irisan video yang sah di kedua detektor dan ketiga kualitas.
6. **Hitung metrik.** Hitung ROC-AUC dan, jika tersedia, skor F1 per metode berdasarkan skor video. Beri setiap metode bobot yang sama dalam rata-rata kelompok. Kelas positif ialah video palsu. Laporkan F1 menurut proporsi sampel dan F1 dengan bobot total kedua kelas setara. Untuk versi kedua, bobot tiap video dalam kelas berukuran n ialah 1/(2n).
7. **Dokumentasikan keterulangan.** Catat revisi Git, konfigurasi, versi perangkat lunak, perangkat keras, operasi nondeterministik, dan penyimpangan dari rancangan. Penggunaan nilai awal yang sama memiliki [batas keterulangan lintas perangkat dan versi](https://raw.githubusercontent.com/pytorch/pytorch/v2.3.0/docs/source/notes/randomness.rst).

## Pertanyaan penelitian dan aturan keputusan

**RQ1. Pada kualitas asli, berapa selisih ROC-AUC dan skor F1 tiap detektor antara metode pertukaran wajah yang dikenal (seen) dan yang belum dikenal (unseen)?**

Pada setiap tingkat kualitas q, ΔAUC(q) = rata-rata AUC FS *seen* − rata-rata AUC FS *unseen*. ΔF1 dihitung dengan urutan yang sama menggunakan bobot kelas setara. Hipotesis utama per detektor ialah H₀ dengan ΔAUC(asli) ≤ 0 dan H₁ dengan ΔAUC(asli) > 0. ΔF1 merupakan ukuran pendukung.

**RQ2. Bagaimana perubahan selisih ROC-AUC tiap detektor antara metode pertukaran wajah yang dikenal dan yang belum dikenal pada kualitas asli, c35, dan c45?**

Γ = ΔAUC(c45) − ΔAUC(asli). H₀ menyatakan Γ ≤ 0 dan H₁ menyatakan Γ > 0. Nilai ΔAUC(c35) turut dilaporkan. Penurunan AUC yang sama besar pada kedua kelompok menghasilkan Γ = 0.

**RQ3. Pada kualitas asli, bagaimana perubahan peringkat detektor berdasarkan ROC-AUC dari kelompok metode pertukaran wajah yang dikenal ke kelompok yang belum dikenal?**

Analisis bersifat deskriptif. AUC terbesar mendapat peringkat 1. Nilai seri pada dua detektor menghasilkan peringkat 1,5. Perubahan posisi = peringkat FS *seen* − peringkat FS *unseen*. Nilai positif menunjukkan kenaikan peringkat. Tanpa dua detektor dengan metode dan video uji yang sama, perubahan peringkat tidak dinilai. Tidak ada uji korelasi untuk RQ3.

### Ketidakpastian RQ1 dan RQ2

Prosedur [bootstrap berkelompok](https://pmc.ncbi.nlm.nih.gov/articles/PMC8586066/) direncanakan sebanyak 10.000 pengulangan dengan pengembalian. Video yang terhubung melalui sumber atau subjek yang sama ditempatkan dalam satu kelompok. Jumlah kelompok pada tiap pengulangan sama dengan jumlah kelompok awal. Versi kualitas, video turunan, dan skor kedua detektor tetap bersama. Video asli hasil pengambilan sampel ulang yang sama digunakan untuk tiap metode. Selisih dan Γ dihitung ulang pada setiap pengulangan.

Interval kepercayaan 95% dilaporkan per estimasi. Empat uji satu arah (dua hipotesis × dua detektor) menggunakan [koreksi Bonferroni](https://itl.nist.gov/div898/handbook/prc/section4/prc473.htm) dengan α = 0,05/4 = 0,0125. H₀ ditolak jika batas bawah satu arah 98,75% (persentil ke-1,25) lebih besar daripada nol. Jika kelompok independen tidak dapat ditelusuri atau jumlahnya tidak memungkinkan penghitungan interval, hasil disajikan secara deskriptif.

## Etika, akses, dan penyimpanan

- Izin akses dan izin pengodean ulang Celeb-DF++ perlu diperiksa sebelum pemrosesan. [Lisensi MIT](LICENSE) mengatur kode proyek. Izin penggunaan data dan bobot mengikuti ketentuan masing-masing pengelola.
- [Deepfake-Eval-2024](https://huggingface.co/datasets/nuriachandra/Deepfake-Eval-2024/blob/main/README.md) dinonaktifkan secara bawaan. Jika akses disetujui, evaluasi eksternal dibatasi pada label visual asli atau palsu. Data ini dikecualikan dari pelatihan, kalibrasi, pemilihan model, serta perhitungan dan penetapan status *seen* atau *unseen*. Hasil eksternal dilaporkan terpisah.
- Gunakan kode acak untuk video dan subjek. Daftar penghubung identitas disimpan terpisah di lokasi terbatas di luar repositori. Wajah masih dapat dikenali setelah penggantian nama. Masa simpan dan penghapusan mengikuti ketentuan pengelola.
- Video, citra wajah, bobot, kunci akses, manifest terisi, dan skor individual tidak dipublikasikan. Berkas [.gitignore](.gitignore) membantu mencegah pencatatan berkas lokal. Periksa daftar berkas sebelum setiap komit. Ketentuan pelaporan tercantum dalam [panduan hasil](results/README.md).
