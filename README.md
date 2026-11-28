# AI Insight — panduan instalasi (Indonesia)
Portal editorial statis berbahasa Inggris. Python membuat draft berbasis tren Hacker News dan RSS; manusia menerbitkan. Tidak ada database berbayar, tidak ada scraping artikel penuh, tidak ada iklan aktif secara default.

## 1. Windows / preview
Ekstrak ZIP. Buka PowerShell di folder project.
```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe build.py --preview
.venv\Scripts\python.exe -m http.server 8000 --directory preview
```
Buka http://localhost:8000. Demo hanya ilustrasi layout; tidak masuk build produksi. Ctrl+C menghentikan server. Build tidak memerlukan library eksternal.

## 2. Konfigurasi dan AI
Edit config.json: name, url (https://domain Anda), publisher (identitas legal/editorial sebenarnya), editor, email. Biarkan launch=false sampai siap. Buat API key di https://aistudio.google.com/apikey. Gunakan project tanpa billing aktif; periksa model/kuota gratis di https://ai.google.dev/gemini-api/docs/pricing. Salin .env.example menjadi .env dan isi key. Jangan commit .env.
```
.venv\Scripts\python.exe engine.py
```
Draft JSON muncul di data/drafts. Jika tidak ada cerita dengan skor cukup tinggi dan dua domain berbeda, tidak ada draft; ini disengaja. Skor adalah heuristik HN-centric, bukan bukti viral global. Judul/excerpt RSS terbatas; pencocokan kata dapat salah, feed dapat berubah atau gagal. Jangan bypass paywall, robots atau terms. Periksa hak penggunaan feed sebelum komersialisasi; ganti sumber jika tidak mengizinkan. Hentikan penggunaan jika sumber keberatan. Tidak ada pengambilan otomatis dari Google Search.

## 3. Review dan penerbitan
Buka JSON draft, baca semua URL sumber secara manual, pastikan membahas peristiwa sama, cek tanggal, fakta, dan atribusi [1], [2]. Tambahkan reporting asli, sumber primer, analisis Anda sendiri pada original_analysis, dan perbaiki title, summary, paragraphs dan category. Hapus pertanyaan verification_questions hanya setelah dijawab. Isi editor dengan nama sebenarnya dan reviewed=true hanya setelah review. Pastikan tidak ada pelanggaran hak cipta, kebijakan publisher, atau klaim kesehatan tanpa dukungan. Minimum internal 100 kata reporting + 50 kata analisis bukan syarat Google dan bukan ukuran kualitas. Jangan memaksakan panjang.
```
.venv\Scripts\python.exe publish.py SLUG_DARI_NAMA_FILE_TANPA_JSON
.venv\Scripts\python.exe build.py
```
Hasil dist hanya memuat artikel yang disetujui. Perbaikan artikel: edit JSON di data/articles dan modified ISO timestamp aktual; jangan ubah published. Tambahkan catatan koreksi di paragraphs. Tidak ada admin UI; review melalui editor JSON.

## 4. GitHub dan Cloudflare Pages
Buat repo GitHub, unggah seluruh folder termasuk .github (jangan unggah .env, preview, dist, .venv). Repo public memiliki standard Actions gratis namun draft juga public; gunakan private jika draft perlu rahasia dan pantau kuota gratis. Settings > Secrets and variables > Actions: tambah GEMINI_API_KEY sebagai secret; opsional GEMINI_MODEL sebagai variable. Actions > Collect AI news drafts > Run workflow. Jadwal 4 kali/hari UTC, bisa terlambat; repo public yang lama tidak aktif bisa menonaktifkan jadwal. Commit hasil review dan push; workflow tidak auto-publish. Jika branch protection menolak push bot, sesuaikan workflow untuk PR atau jalankan manual.
Cloudflare dashboard > Workers & Pages > Create > Pages > Connect to Git. Pilih repo, branch main, framework None, build command `python3 build.py`, output directory `dist`. Set PYTHON_VERSION jika dibutuhkan. Tambahkan domain pada Custom domains; apex memerlukan nameserver Cloudflare, subdomain dapat memakai CNAME sesuai petunjuk dashboard. Pertahankan record email saat mengganti DNS. Redirect pages.dev dan varian www/non-www ke canonical domain. Sebelum launch, isi identitas, sesuaikan privacy/legal, buat beberapa artikel berkualitas, set launch=true, commit. Preview/non-launch noindex; jangan menghapus noindex sebelum siap. Gunakan Cloudflare Access bila perlu menjaga preview private (noindex bukan akses kontrol).

## 5. SEO dan AdSense
Verifikasi domain di Search Console, submit sitemap.xml dan news-sitemap.xml; periksa URL Inspection, Rich Results Test, PageSpeed Insights pada URL produksi. Tidak ada jaminan indexing, ranking atau AdSense. Jangan membeli traffic atau meminta klik iklan. Tidak ada minimum jumlah artikel resmi yang dijanjikan. Tambahkan foto editorial asli/berlisensi dengan alt dan ukuran, jika tersedia; cover SVG bawaan hanyalah ilustrasi generik dan tidak dimasukkan sebagai gambar NewsArticle. Untuk rich result gambar, gunakan foto spesifik artikel yang memenuhi panduan Google dan tambahkan metadata setelah tersedia.
AdSense: isi adsense_publisher dengan pub-16digit asli untuk menghasilkan ads.txt saat launch. Untuk verifikasi gunakan metode yang tersedia di dashboard. Iklan hanya dimuat pada halaman artikel jika consent_ready=true dan ID valid. Sebelum mengaktifkan, siapkan Google-certified CMP melalui Privacy & messaging untuk wilayah yang relevan (EEA, UK, Switzerland), uji consent/revocation dan sesuaikan privacy policy. Flag consent_ready hanya konfirmasi operator, bukan implementasi CMP; jangan aktifkan sebelum konfigurasi dan approval yang diperlukan. Gunakan Auto ads dashboard, hindari overlay mengganggu, iklan berlebihan, dan iklan dekat tombol navigasi. Jangan monetisasi konten yang melanggar publisher policies; kode tidak menggantikan review kebijakan per artikel. Periksa persyaratan hukum lokal, identitas, data retention dan kontak. Tidak ada analytics/third-party tracker default.

## Referensi resmi (diperiksa 28 November 2026)
- https://developers.google.com/search/docs/fundamentals/using-gen-ai-content/
- https://developers.google.com/search/docs/essentials/spam-policies
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/appearance/structured-data/article
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap
- https://support.google.com/adsense/answer/10502938
- https://support.google.com/adsense/answer/13554116
- https://support.google.com/adsense/answer/12171612
- https://developers.cloudflare.com/pages/get-started/git-integration/
- https://developers.cloudflare.com/pages/configuration/custom-domains/
- https://ai.google.dev/gemini-api/docs/pricing

## Batasan
Target biaya nol dengan free tiers, bukan jaminan; kuota/model dapat berubah. API eksternal memerlukan akun/koneksi dan tidak diuji live dalam paket ini. Desain responsive melalui CSS; uji browser dan performa produksi tetap diperlukan. Tidak ada domain atau publisher ID pengguna yang dikonfigurasi. Jangan gunakan demo sebagai berita sungguhan.

