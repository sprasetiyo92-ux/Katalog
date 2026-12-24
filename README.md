# gantengnyajatim.com
Website untuk konsumen: katalog sewa mobil dan paket wisata. Domain diatur lewat file `CNAME` (jangan dihapus). Jangan menaruh link aplikasi internal di sini.

Ubah harga, mobil, paket, atau medsos di `data/*.json`, tampilan di `template.html`, lalu jalankan `python3 build.py`. Jangan mengubah `index.html` atau `en/index.html` langsung.

Dua bahasa: `/` Indonesia dan `/en/` Inggris. Setiap teks baru harus diberi terjemahan di `data/en.json`; `build.py` berhenti dan menyebut teks yang belum ada.
