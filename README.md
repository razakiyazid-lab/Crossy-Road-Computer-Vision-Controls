# 🖐️ Crossy Road Hand Gesture Controller

Antarmuka pelacakan tangan *real-time* berbasis **Python**, **OpenCV**, dan **MediaPipe** untuk mengontrol game **Crossy Road** serta navigasi desktop tanpa menggunakan keyboard atau kontroler fisik (*hands-free*). Proyek ini dirancang dengan fokus pada **aksesibilitas**, responsivitas tinggi, dan kemudahan penggunaan.

---

## ✨ Fitur Utama

* **Kontrol Hands-Free & Aksesibilitas:** Memungkinkan pengguna memainkan game cepat seperti Crossy Road atau menavigasi aplikasi desktop cukup dengan gerakan tangan di depan webcam.
* **Deteksi Gestur Real-Time:** Menggunakan **MediaPipe Hands** untuk melacak 21 titik *landmark* tangan dengan latensi rendah.
* **Bebas Input Ganda (Debouncing & Cooldown):** Dilengkapi sistem jeda otomatis (*cooldown*) dan validasi status agar satu gerakan tangan tidak memicu tombol berulang kali secara tidak sengaja.
* **Fitur Lock / Unlock Otomatis:** Kepalkan tangan selama 1.5 detik untuk mengunci/membuka kontroler sehingga gerakan tangan saat istirahat tidak mengganggu permainan.
* **Visual HUD Interaktif:** Menampilkan status mode aktif, FPS, petunjuk kontrol (bisa disembunyikan dengan tombol `H`), serta jejak visual arah gerakan.

---

## 🎮 Mode Kontrol yang Tersedia

Repositori ini mendukung beberapa pendekatan gestur (sesuaikan dengan file `.py` yang kamu jalankan):

### 1. Mode Swipe (Direkomendasikan)
* **Geser tangan ke Atas** → `Arrow Up` (Maju)
* **Geser tangan ke Bawah** → `Arrow Down` (Mundur)
* **Geser tangan ke Kiri** → `Arrow Left` (Kiri)
* **Geser tangan ke Kanan** → `Arrow Right` (Kanan)
* **Kepal tangan (tahan 1.5 detik)** → `LOCK / UNLOCK`

### 2. Mode Arah Telunjuk (D-Pad)
* **Tunjuk ke Atas** → `Arrow Up`
* **Tunjuk ke Bawah** → `Arrow Down`
* **Tunjuk ke Kiri** → `Arrow Left`
* **Tunjuk ke Kanan** → `Arrow Right`
* **Telapak terbuka (5 jari)** → `IDLE` (Reset untuk mengulang arah yang sama)
* **Kepal tangan (tahan 1.5 detik)** → `LOCK / UNLOCK`

### Pintasan Keyboard
* `H` : Menampilkan / menyembunyikan teks petunjuk di layar
* `Q` : Keluar dari program

---

## 🛠️ Instalasi

Pastikan Python 3.8+ sudah terinstal di komputermu.

1. **Clone repositori ini**
   ```bash
   git clone [https://github.com/username-kamu/nama-repo-kamu.git](https://github.com/username-kamu/nama-repo-kamu.git)
   cd nama-repo-kamu
