# 📊 Factory Andon & Finishgoods Combined Dashboard

Dashboard agregator berbasis web menggunakan **Python (Flask)** yang menggabungkan data *real-time* Andon produksi dan status *Finishgoods* dari beberapa sumber server lokal ke dalam satu layar pemantauan terpusat untuk area produksi (**CSKD**, **ACQ**, **Line ABA**, dan **DMS**).

---

## ✨ Fitur Utama

* **🔄 Multi-Source Data Aggregation**
  * Mengintegrasikan aliran data monitoring Andon dan *Finishgoods* secara bersamaan dalam satu antarmuka terpadu.
* **📺 Production Floor TV Display Optimization**
  * Tata letak responsif bervisibilitas tinggi yang dirancang khusus untuk layar Smart TV di lantai produksi.
* **⚡ Lightweight & Self-Hosted Architecture**
  * Berjalan ringan di jaringan lokal pabrik untuk pemantauan status lini produksi tanpa latensi eksternal.

---

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Frontend:** HTML5, CSS3, JavaScript, Jinja2
* **Integration & Deployment:** REST/Local Network HTTP Integration, Self-Hosted Local Server

---

## 🚀 Cara Menjalankan di Lokal

### 1. Clone Repositori
```bash
git clone [https://github.com/ibnusubhan/dashboard-andon-gabungan.git](https://github.com/ibnusubhan/dashboard-andon-gabungan.git)
cd dashboard-andon-gabungan


2. Buat & Aktifkan Virtual Environment
Bash
python -m venv venv
Windows:

PowerShell
venv\Scripts\activate
macOS / Linux:

Bash
source venv/bin/activate
3. Install Dependensi
Bash
pip install -r requirements.txt
4. Jalankan Aplikasi
Bash
python app.py