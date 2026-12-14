# Panduan pengelolaan data

Repositori hanya memuat templat kosong. Untuk pengujian setelah izin diperoleh, salinan terisi disimpan di lokasi terbatas di luar repositori. Gunakan UTF-8 dan pemisah koma. Nilai kosong menandai informasi yang belum tersedia atau tidak berlaku. Tulis kode acak, bukan identitas asli, jalur berkas, gambar, alamat video, atau kunci akses. Daftar penghubung kode dan nama disimpan terpisah dari data analisis.

## Urutan pencatatan

| Templat | Satuan baris atau berkas | Pemeriksaan sebelum analisis |
| --- | --- | --- |
| [verification.template.csv](verification.template.csv) | Satu baris per pasangan bobot dan metode | Versi, SHA-256, izin, pelatihan, penyetelan, dan keterpisahan sumber serta subjek |
| [videos.template.csv](videos.template.csv) | Satu baris per himpunan data, video dasar, dan kualitas | Label visual, asal video, identitas samaran, partisi, kelompok, dan indeks bingkai |
| [exclusions.template.csv](exclusions.template.csv) | Satu baris per alasan eksklusi pada suatu tahap | Kode video, kualitas, bobot yang terdampak, tahap, dan alasan |
| [scores.template.csv](scores.template.csv) | Satu baris per pengujian, himpunan data, video, kualitas, dan bobot | Jumlah bingkai sah dan probabilitas kelas palsu untuk video yang memenuhi kriteria |
| [run.template.json](run.template.json) | Satu berkas per pelaksanaan | Revisi kode, versi data, izin, parameter, lingkungan, dan catatan penyimpangan |

## Ketentuan pengisian

- **Verifikasi.** Gunakan kode A1 atau A2 dari [kartu model](../configs/model_cards.json). B1 dicatat terpisah. Nama metode mengikuti kolom `method` pada [matriks awal](../configs/method_map.csv). Nama direktori pengelola ada di kolom `folder`. Nilai `proposed_group` belum menjadi label akhir. Catat rujukan pelatihan dan penyetelan. Isikan `exposure` dengan `seen`, `unseen`, atau `unknown`. Isikan `decision` dengan `include`, `exclude`, atau `defer`. Status yang tidak diketahui dikeluarkan dari analisis utama. Tunda penggunaan bobot jika izin atau pemisahan data belum dapat diverifikasi.
- **Pemisahan.** Gunakan kode yang tetap untuk video sumber dan subjek yang sama. Bedakan kode subjek sumber dan subjek sasaran. Video turunan yang terhubung melalui satu sumber atau subjek mendapat `cluster_id` yang sama. Ketiga versi kualitas berbagi `video_id`. Jangan membuat kelompok independen baru hanya karena nama berkas berbeda. Gunakan partisi `test` untuk data sasaran dan `source_validation` untuk kalibrasi sumber yang terpisah.
- **Label dan kualitas.** Kolom `visual_label` bernilai `real` atau `fake` pada sampel terpilih. Kolom `method` dikosongkan untuk video asli. Pada data utama, metode wajib diketahui untuk video palsu. Pada data eksternal, label visual yang diketahui cukup untuk menetapkan kelas, tetapi tidak untuk menetapkan paparan metode. Gunakan `original`, `c35`, dan `c45` untuk data utama. Catat SHA-256 per berkas. Nilai ini digunakan untuk memeriksa integritas, bukan untuk menyamarkan identitas.
- **Bingkai dan skor.** Simpan 32 indeks bingkai berbasis nol sebagai larik JSON di dalam satu kolom CSV yang diapit tanda petik. Pertahankan indeks yang sama untuk tiga tingkat kualitas. Isi `valid_frames` dengan bilangan bulat dari 16 hingga 32 serta `fake_probability` dengan rata-rata probabilitas pada rentang 0–1. Video yang tidak memenuhi syarat dicatat di daftar eksklusi. Jangan mengganti skor yang tidak tersedia dengan nol.
- **Alasan eksklusi.** Gunakan kode `duplicate`, `decode_error`, `unknown_label`, `missing_method`, `missing_source`, `overlap`, `unknown_exposure`, `insufficient_frames`, atau `outside_intersection`. Kolom bobot boleh kosong jika alasan berlaku sebelum penetapan detektor. Jumlah video yang dikeluarkan dihitung berdasarkan kode video unik.
- **Pelaksanaan.** Nilai kosong pada templat lingkungan belum diverifikasi. Catat versi perangkat lunak yang benar-benar digunakan, nilai awal 42, parameter pengodean, aturan pemilihan wajah, versi dan ambang setiap bobot beserta sumbernya, serta operasi nondeterministik. Simpan ringkasan keputusan di `checkpoint_evidence` tanpa menyalin identitas atau kunci. Pencatatan versi lingkungan dilakukan setelah kompatibilitas diperiksa.
