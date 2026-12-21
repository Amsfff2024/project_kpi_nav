# RAN Control Center V8.0 · Pilot satu pengguna

Simpan kode di repository privat. Gunakan layanan hosting yang diizinkan untuk data operasional RAN. Jika akses hanya melalui VPN atau jaringan internal, gunakan host internal yang memiliki akses resmi.

## Deploy melalui GitHub dan Render

1. Ekstrak ZIP. Buat repository Private di https://github.com/new dan centang Add README agar menu Add file tersedia.
2. Pilih Add file → Upload files. Seret isi folder hasil ekstrak termasuk folder nav dan flash. Pilih Commit changes. Pastikan Dockerfile, app.py, index.html, nav/ dan flash/ langsung terlihat di halaman utama repo. Jangan unggah data hasil pencarian.
3. Di https://dashboard.render.com/ pilih New → Web Service → GitHub. Berikan akses hanya ke repository yang baru dibuat. Pilih branch utama dan runtime Docker. Biarkan Root Directory kosong. Gunakan satu instance. Pilih kapasitas sesuai kebutuhan Chromium dan periksa biaya sebelum konfirmasi.
4. Tambahkan environment variable RAN_PASSWORD. Gunakan Generate atau password manager untuk membuat sandi ASCII acak minimal 24 karakter. Simpan di password manager. Jangan masukkan ke GitHub. Health Check Path memakai /health. Port mengikuti PORT dari Render.
5. Pilih Deploy Web Service. Setelah Live, buka URL HTTPS. Login dengan username ran dan sandi tadi. Jangan bagikan URL beserta sandi. HTTP Basic tersimpan oleh browser sehingga gunakan profil pribadi dan tutup semua jendela privat setelah selesai.
6. Uji satu Site ID yang diizinkan. Pilih NAV + Alarm dahulu, lalu RAN Flash. Jika berhasil, pilih keduanya. Dashboard pertama terbuka di tab yang sama saat proses selesai. Tekan Back untuk membuka laporan lain dan mengunduh file.

## Batasan dan pemecahan masalah

- Ini layanan web dengan alamat publik yang dilindungi HTTP Basic. Repo privat tidak membatasi akses jaringan ke layanan. Satu akun dapat melihat semua riwayat. Untuk tim gunakan SSO, pembatasan jaringan, dan isolasi data per akun.
- Chromium berjalan tanpa tampilan. Situs sumber harus dapat diakses dari host tanpa login manual. Jika gagal, cek izin akses jaringan, perubahan antarmuka, dan memori host. Jangan menonaktifkan pengamanan sumber. Jika build gagal, lihat log build Render. Jika login gagal, cek RAN_PASSWORD dan deploy ulang.
- Satu proses aktif. NAV menggunakan 15 hari dan menyelaraskan waktu alarm dengan data NAV. Alarm aktif sesudah akhir NAV dapat dilihat melalui Full Alarm Table. Flash menggunakan 7 hari. Hasil berupa dua HTML terpisah. Tampilan online memakai grafik offline tanpa CDN. Fitur tambahan yang memerlukan CDN dapat terbatas.
- Hasil, log dan screenshot kegagalan berada di direktori sementara server. Hanya HTML, CSV dan Excel hasil tahap berhasil tersedia lewat web. Riwayat hilang saat restart. Pembersihan dilakukan saat permintaan berikutnya setelah 24 jam. Maksimal 100 proses tersimpan. Setiap tahap dibatasi 30 menit.
- Diuji lokal dengan ekspor sebelumnya untuk kedua generator dan simulasi proses pada API. Build Docker, koneksi dari Render ke RAN Tools, tampilan browser online dan unduhan dari Render perlu diuji setelah deploy.
