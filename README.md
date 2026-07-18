# SmartPath — Web E-Learning dengan Fitur Adaptive Quiz

SmartPath adalah platform e-learning modern yang dilengkapi dengan **Adaptive Quiz Engine** untuk personalisasi tingkat pemahaman siswa secara real-time. Jika siswa menjawab benar, kesulitan soal berikutnya dinaikkan; jika salah, kesulitan diturunkan ke level dasar dan sub-bab terkait ditandai sebagai "belum dipahami" untuk rekomendasi materi remedial.

## Fitur Utama
1. **Manajemen Materi Terstruktur**: Materi disusun berurutan (sekuensial) dengan navigasi sub-bab dan status penguasaan kompetensi.
2. **Sequential Progress Gate**: Siswa tidak dapat membuka materi berikutnya sebelum menekan tombol "Selesai Membaca" dan lulus kuis terkait dengan skor minimal **70%**.
3. **Adaptive Quiz Engine (Real-Time)**:
   - Baseline awal dimulai pada **Level 2 (Medium)**.
   - Jawaban **Benar** $\rightarrow$ kesulitan naik (+1) untuk soal berikutnya (Max Level 3 / Hard).
   - Jawaban **Salah** $\rightarrow$ kesulitan turun ke **Level 1 (Easy)** dan sub-bab tersebut ditandai sebagai **"belum dipahami"** oleh siswa tersebut.
4. **Instan Scoring & Rekomendasi Remedial**: Hasil kuis dihitung berdasarkan bobot kesulitan soal yang dijawab benar. Siswa yang tidak lulus otomatis disuguhkan daftar materi remedial yang relevan.
5. **Dashboard Analitik Pengajar**: Memberikan statistik agregat tentang jumlah pelajar, nilai rata-rata kelas, tingkat kelulusan, dan tabel sub-bab tersulit yang paling banyak dijawab salah oleh siswa (kolektif).
6. **Desain Visual Premium**: Tampilan dark-theme dengan nuansa *glassmorphism* modern, transisi halaman instan (SPA) tanpa reload, feedback loading interaktif, dan konfirmasi pengiriman kuis (human error prevention).
7. **Hybrid Dual-Mode (Offline Simulation Fallback)**: Aplikasi secara otomatis mendeteksi jika backend server aktif. Jika server mati/tidak terpasang, aplikasi beralih secara mulus ke **Mode Simulasi Lokal** menggunakan `localStorage` browser sehingga semua alur (registrasi, login, membaca materi, kuis adaptif, skor instan, remedial, dashboard) tetap dapat diuji 100% secara langsung!

---

## Struktur Proyek
```
smartpath/
├── backend/
│   ├── database.py           # Konfigurasi database SQLAlchemy
│   ├── models.py             # Model DB (User, Material, SubChapter, Question, Progress, dsb)
│   ├── schemas.py            # Validasi request/response dengan Pydantic
│   ├── seed.py               # Pengisian data awal (course, sub-chapter, questions, user mock)
│   ├── main.py               # API endpoints FastAPI & penyajian static files
│   └── verify_adaptive_logic.py # Skrip verifikasi logika adaptasi kuis
├── frontend/
│   ├── index.html            # Template HTML utama (SPA shell)
│   ├── css/
│   │   └── style.css         # Styling glassmorphism premium & responsif
│   └── js/
│   │   └── app.js            # Router SPA, state controller, & Engine Simulasi Lokal
├── requirements.txt          # Dependensi Python
└── README.md                 # Petunjuk penggunaan (file ini)
```

---

## Cara Menjalankan

### Cara 1: Menggunakan Mode Simulasi Lokal (Instan & Tanpa Instalasi Python)
Karena aplikasi dilengkapi dengan **Simulation Engine**, Anda dapat mengujinya langsung tanpa perlu menginstal Python:
1. Navigasi ke direktori `frontend/`.
2. Klik ganda file `index.html` untuk membukanya di browser web Anda (Chrome/Firefox/Edge).
3. Anda akan melihat indikator orange **"Mode Simulasi Lokal"** di bagian atas layar.
4. Masuk menggunakan akun bawaan:
   - **Siswa (Pelajar)**: Username: `siswa` | Password: `siswa123`
   - **Guru (Pengajar)**: Username: `guru` | Password: `guru123`
5. *Catatan*: Anda juga bisa meregistrasikan akun baru langsung dari halaman registrasi!

### Cara 2: Menjalankan Backend FastAPI Resmi (Python)
Jika komputer Anda memiliki Python terpasang, ikuti langkah berikut:
1. Pastikan Anda berada di folder proyek `smartpath/`.
2. Pasang dependensi yang diperlukan:
   ```bash
   pip install -r requirements.txt
   ```
3. Lakukan pengisian data awal (seeding database):
   ```bash
   python backend/seed.py
   ```
4. Jalankan server FastAPI:
   ```bash
   uvicorn backend.main:app --reload
   ```
5. Buka browser Anda di: `http://localhost:8000`. Aplikasi akan berjalan secara penuh terhubung dengan database SQLite backend.
