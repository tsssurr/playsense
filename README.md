# 🎮 Sistem Klasifikasi ESRB Video Game Rating (Flask Web App)

Aplikasi Web Sains Data untuk memprediksi kelayakan usia video game berdasarkan **Entertainment Software Rating Board (ESRB)** memanfaatkan algoritma **Machine Learning** (Random Forest, C4.5 Decision Tree, dan K-Nearest Neighbor).

Aplikasi ini dikembangkan untuk memenuhi ketentuan **Tugas Kelompok 2 (Tahap Final) Mata Kuliah Sains Data - Program Studi Informatika, Universitas Udayana**.

---

## 🎨 Konsep Desain GUI
- **Tema:** *Aesthetic Neutral & Minimalist*
- **Palet Warna:** Slate charcoal (`#0F172A`), soft warm background (`#F8F9FA`), subtle borders (`#E2E8F0`), dan aksen badge rating yang muted dan elegan.
- **Tipografi:** Google Font *Plus Jakarta Sans*.

---

## 🚀 Fitur Aplikasi
1. **🎯 Prediksi Interaktif (Single Game):**
   - Input judul game dan platform (*Console* vs *Non-Console*).
   - Checkbox untuk 31 *content descriptors* (dikelompokkan ke dalam kategori tab yang rapi).
   - Pilihan model: Random Forest, C4.5, KNN, atau komparasi ketiganya sekaligus.
   - Hasil prediksi berupa badge rating besar, persentase keyakinan (*confidence score*), dan penjelasan rating.
2. **📁 Prediksi Batch (Upload CSV):**
   - Unggah berkas CSV untuk mengklasifikasi banyak game sekaligus.
   - Tersedia tombol unduh template sampel CSV dan tombol unduh hasil prediksi.
3. **📊 Evaluasi & Perbandingan Model:**
   - Grafik batang akurasi interaktif menggunakan **Chart.js**.
   - Matriks kebingungan (*Confusion Matrix*) untuk masing-masing model.
   - Tabel metrik lengkap (*Precision, Recall, F1-Score, Support*).
4. **🗄️ Database Riwayat Prediksi (SQLite3):**
   - Setiap prediksi tersimpan otomatis secara permanen ke `database/esrb_history.db`.
   - Fitur pencarian instan, unduh log riwayat (CSV), dan reset database.
5. **📖 Eksplorasi Dataset & Panduan ESRB:**
   - Ringkasan statistik dataset dan glosarium 31 fitur deskriptor konten.

---

## 💻 Cara Menjalankan di Laptop

Buka terminal di folder proyek ini:

```bash
cd /Users/kanyaardisakanani/.gemini/antigravity/scratch/esrb_rating_app
```

### Opsi 1 (Paling Cepat via Script):
```bash
./run.sh
```

### Opsi 2 (Manual):
```bash
source venv/bin/activate
python app.py
```

Setelah aplikasi berjalan, buka peramban (*browser*) Anda di:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 📂 Struktur Direktori Proyek
```text
esrb_rating_app/
├── app.py                      # Backend controller Flask & SQLite
├── run.sh                      # Shell script untuk menjalankan web
├── requirements.txt            # Daftar library Python
├── database/                   # Folder database SQLite3
│   └── esrb_history.db         # Database lokal SQLite3
├── model/                      # File model & dataset
│   ├── Video_games_esrb_rating.csv
│   ├── test_esrb.csv
│   ├── random_forest_esrb.joblib
│   ├── c45_esrb.joblib
│   ├── knn_esrb.joblib
│   └── model_features.joblib
├── static/
│   ├── css/
│   │   └── style.css           # Styling aesthetic neutral kustom
│   └── js/
│       └── main.js             # Skrip interaktif tab, preset, & pencarian
└── templates/
    ├── base.html               # Layout induk (navbar & footer)
    ├── index.html              # Halaman formulir & hasil prediksi
    ├── batch.html              # Halaman unggah CSV
    ├── evaluation.html         # Halaman grafik komparasi & evaluasi
    ├── history.html            # Halaman tabel riwayat SQLite3
    └── dataset.html            # Halaman dokumentasi dataset & ESRB
```
