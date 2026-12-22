# Copy Skills

**Tiru gaya editingnya. Pakai ceritamu sendiri.**

Copy Skills membantu AI mempelajari video referensi dan menerapkan teknik editingnya ke foto atau klip baru. Simpan hasil analisis sebagai `style.json`, lalu gunakan profil itu untuk proyek berikutnya.

[English guide](README.md) · [Instruksi skill](skills/copy-skills/SKILL.md) · [Contoh profil](skills/copy-skills/references/example.json) · [MIT](LICENSE)

**Versi pengembangan 0.16.5 (perbaikan prasyarat dan pencarian font).** Penahanan distribusi dan blind test v0.16.1 tetap berlaku. Baca [audit keamanan dan batas pembaruan](evals/technical-security.md). Lihat [perubahan arsitektur](evals/architecture.md) dan [kriteria rilis](evals/release-checklist.md). Perbarui seluruh folder sekaligus. Pratinjau kini mengikuti [batas FPS, dimensi dan durasi](skills/copy-skills/references/render-reliability.md) serta memerlukan penyimpanan yang mendukung hard link.

## Mulai tanpa ribet

**Sudah terpasang?** Kirim referensi dan foto/klip sekaligus: “Pakai Copy Skills untuk edit bahan ini seperti video referensi. Sesuaikan sendiri.” Kirim referensi saja jika hanya ingin analisis.

**Belum terpasang?** Di AI yang bisa membaca file, kirim [link GitHub](https://github.com/jawirdev/copy-skills) dan minta AI membaca [SKILL.md](skills/copy-skills/SKILL.md) serta modul terkait. Jika GitHub tidak dapat dibuka, [unduh ZIP repository](https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip) dan berikan folder skill lengkap (atau ZIP jika AI bisa mengekstraknya). Lampirkan bahan dan brief dalam pesan yang sama. Membaca file tidak berarti memasang skill secara permanen. Jika AI tidak dapat mengakses video atau file, gunakan frame/audio yang bisa dibaca atau host lain.

Skill tidak membutuhkan riwayat chat pembuatnya. AI memeriksa akses media dan alat, bertanya hanya jika informasi penting tidak bisa disimpulkan, serta memakai preferensi proyek yang sedang dikerjakan. Lihat [panduan mulai](skills/copy-skills/references/start.md) dan [analisis gaya baru](skills/copy-skills/references/generalization.md). Penggunaan lintas AI dan genre belum dibuktikan melalui benchmark agent.

Buka [matriks kompatibilitas dan hasil pengujian](evals/compatibility.md) untuk lokasi instalasi, batas tiap platform dan pilihan saat alat tidak tersedia. Contoh singkat, “Ikuti gerakan A, gunakan musik B dan pakai fotoku untuk visualnya.” Tanpa bahan, coba “Buat judul tiga detik dari bentuk sederhana.”

Lihat [hasil pengukuran performa](evals/performance.md) untuk waktu, RAM, penyimpanan sementara dan perbandingan hasil. [Panduan render](skills/copy-skills/references/render-reliability.md) menjelaskan pratinjau, jumlah worker dan pemulihan bagian yang gagal.

Untuk aset visual baru, Copy Skills dapat memilih [skill pendamping opsional](skills/copy-skills/references/visual-companions.md) untuk art direction, generasi gambar, desain statis atau UI. Gaya mengikuti brief dan referensi, bukan satu estetika tetap. Tidak wajib memasang skill lain dan tidak otomatis mengaktifkan layanan eksternal atau hook. [Rencana evaluasi visual](evals/visual-companions.md).

Untuk adegan yang saling berkaitan, [panduan motion](skills/copy-skills/references/motion-quality.md) menambahkan pilihan komposisi ruang bersama, kamera virtual yang berkelanjutan, transformasi layer dan keterbacaan lirik. Tetap gunakan cut jika sesuai karakter editing; ini panduan, bukan mesin kamera baru.

[Panduan pacing visual independen](skills/copy-skills/references/pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio) memisahkan cue audio/teks dari batas adegan, kamera dan durasi layer. Satu adegan dapat memuat beberapa kelompok ucapan atau lirik; audio cepat tidak otomatis memerlukan cut cepat. Ini panduan adaptif, bukan detektor adegan otomatis.

## Instalasi (opsional)

Dengan [Agent Skills CLI](https://github.com/vercel-labs/skills) (memerlukan Node.js dan npm):

```sh
npx skills add jawirdev/copy-skills --skill copy-skills
```

Pilih agent yang didukung oleh installer. Untuk instalasi manual, salin seluruh folder `skills/copy-skills/` sesuai dokumentasi agent. Kemampuan analisis dan rendering bergantung pada akses media dan eksekusi agent; belum semua agent diuji.

## Pembaruan skill

AI diarahkan mengecek [versi terbaru](skills/copy-skills/version.json) sekali saat memulai proyek baru jika akses diizinkan. Lihat [panduan pembaruan](skills/copy-skills/references/updates.md). Salinan hasil instalasi atau upload ZIP tetap perlu diperbarui secara eksplisit. Offline tetap bisa digunakan. Pemeriksaan tidak menginstal kode atau menimpa pekerjaan otomatis.

## Mulai dari satu video

Salin folder [skills/copy-skills](skills/copy-skills) lengkap ke direktori skill yang digunakan aplikasi AI kamu. Pilih **Copy Skills** jika sudah tersedia. Untuk aplikasi yang bisa membaca berkas tanpa instalasi, berikan folder lengkap dan minta AI mengikuti SKILL.md. Detail yang dapat diperiksa bergantung pada akses AI ke file video, audio, dan alat eksekusi.

**1 · Pelajari referensi**

> Pakai Copy Skills untuk membedah video terlampir. Periksa teks kecil, gerak per frame, ritme potongan, transisi, warna, musik dan efek suara. Tunjukkan bukti waktunya, bagian yang masih perkiraan, dan buat style.json yang bisa kupakai lagi.

**2 · Terapkan ke materi baru**

> Gunakan style.json ini untuk tiga klip saya. Buat video vertikal 12 detik. Pertahankan tempo pembukaan dan hubungan bunyi klik dengan gerak teks. Gunakan bahasa Indonesia, warna merek saya, dan audio baru. Render jika tersedia.

**3 · Periksa hasil**

> Bandingkan hasil render dengan profil tadi. Tunjukkan bagian yang sulit dibaca, potongan yang meleset dan suara yang tidak sinkron. Perbaiki lalu cek ulang.

## Adaptasi, bukan sekadar copy-paste

Mode adaptif menjadi default. AI mempertahankan karakter dan tujuan visual referensi sambil menyesuaikan komposisi, timing, aset dan efek dengan brief pengguna. Pilih faithful untuk replikasi dekat atau creative untuk improvisasi lebih bebas. Perbedaan rasio, jumlah foto, panjang teks dan musik bisa memerlukan timeline baru. Lihat [panduan adaptasi](skills/copy-skills/references/adaptation.md). Alat opsional `fit_holds.py` membantu membagi durasi shot baru tanpa melanggar batas minimum; keputusan kreatif dan audio tetap ditangani AI/editor.

## Apa yang ikut saat durasi berubah?

Contoh simulasi dari profil bawaan. Waktu potongan mengikuti proporsi video, sedangkan durasi gerak pendek dan jarak suara ke potongan dapat dikunci.

| Peristiwa | Referensi 6 detik | Target 12 detik |
| --- | ---: | ---: |
| Bunyi sebelum pergantian gambar | 1,160 dtk | 2,360 dtk |
| Gambar berganti | 1,200 dtk | 2,400 dtk |
| Durasi animasi teks | 240 ms | 240 ms |
| Awal pesan penutup | 4,000 dtk | 8,000 dtk |

## Perbaiki bahan tanpa mengubah konten asli

[Panduan aset](skills/copy-skills/references/asset-design.md) membolehkan membangun ulang elemen desain sederhana jika hasilnya lebih baik, sambil menjaga foto, footage, identitas merek dan informasi faktual. [Grafis dan efek](skills/copy-skills/references/visual-effects.md) mencakup shape, gradient, border, reveal, shine, easing tambahan dan fit tanpa crop. Efek kompleks masih memerlukan editor yang sesuai.

## Renderer eksternal (opsional)

[Bridge renderer](skills/copy-skills/references/external-renderers.md) menjalankan CLI Remotion atau HyperFrames yang tersedia pada proyek lokal tepercaya di POSIX, lalu memeriksa frame, timing, ukuran dan audio sebelum menerbitkan MP4. Tidak menginstal engine otomatis, tidak mengubah profil menjadi proyek otomatis, dan bukan sandbox. Periksa hasil smoke test dan lisensi masing-masing engine.

## Pacing terukur dan review

[Alat pacing](skills/copy-skills/references/pacing-review.md) menyediakan kandidat cut, statistik durasi shot, distribusi tempo, dan perbandingan referensi dengan target. Sebagian kode MIT diadaptasi dari Open Edits dan REAV; lihat [atribusi dan lisensi](skills/copy-skills/THIRD_PARTY_NOTICES.md). Review terpisah digunakan bila tersedia, dengan bukti render sebelum/sesudah. Kandidat cut dan angka perbandingan bukan bukti kualitas editing secara langsung.

## Audio dan teknik editing

[Panduan audio](skills/copy-skills/references/audio.md) mencakup loudness, silence, kandidat perubahan RMS, dan pemeriksaan waktu awal, puncak, dan akhir gerak terhadap audio target. [Perpustakaan teknik](skills/copy-skills/references/techniques.md) berisi tujuh resep layer yang bisa diadaptasi. [Finishing lokal](skills/copy-skills/references/finishing.md) mendukung mixing cue audio, gain, fade, ducking opsional untuk trek pilihan dan pemeriksaan teknis MP4 melalui FFmpeg. [Analisis lanjutan opsional](skills/copy-skills/references/advanced-analysis.md) memakai librosa untuk estimasi beat, aksen spektral dan tempo per bagian dan OpenCV untuk gerakan area, skala dan rotasi. Periksa estimasi dengan mendengarkan audio. Lihat [hasil pengujian audio](evals/audio-sync.md). Render optical-flow dan mixing lanjutan memerlukan alat lain. [Protokol benchmark](evals/benchmark.md) belum memiliki hasil pengujian AI nyata.

## Coba alat lokal

Jalankan dari folder utama repo dengan Python 3.11+, FFmpeg dan ffprobe. Pengujian menggunakan FFmpeg 7.1.6 dengan libx264. Tiga perintah dasar ini cukup memakai pustaka standar Python. Gunakan folder kerja baru. Ganti nama file sesuai materi milikmu.

~~~sh
mkdir work
python3 skills/copy-skills/scripts/scan.py referensi.mp4 work/review
python3 skills/copy-skills/scripts/retime.py skills/copy-skills/references/example.json 12000 work/plan.json
python3 skills/copy-skills/scripts/roughcut.py work/plan.json work/preview.mp4 awal.png isi.mp4 akhir.jpg
~~~

- **scan.py** mencatat metadata, perubahan gambar per frame dan level suara per 10 ms bila ada. Perbandingan otomatis memakai gambar kecil 160 × 90. AI perlu memeriksa sumber asli untuk detail kecil, isi teks dan jenis suara.
- **retime.py** menyusun jadwal baru. Perintah di atas memakai contoh fiktif. Untuk proyek asli, ganti contoh dengan profil yang dibuat AI setelah memeriksa sumber.
- **roughcut.py** membuat pratinjau MP4 tanpa suara, satu file per shot dasar ber-ID S. Video yang pendek akan menahan frame terakhir. Gunakan sumber SDR dengan piksel persegi. Pratinjau hanya menunjukkan ritme potongan. Untuk menambahkan teks dan efek, lanjutkan ke alat di bawah ini.

## Cocokkan font dan efek

> Bandingkan video referensi dengan hasil edit saya pada momen yang sama. Ukur posisi dan ukuran setiap elemen. Uji beberapa font dengan kata yang sama. Periksa frame sebelum, saat, dan sesudah efek. Perbaiki selisihnya, render ulang, lalu tunjukkan bagian yang masih berbeda.

Pasang dependensi tambahan di lingkungan Python proyek. Gunakan [panduan pengukuran](skills/copy-skills/references/fidelity.md) dan [contoh layer](skills/copy-skills/references/layers.json). Ganti koordinat, teks dan berkas font sesuai sumber. Contoh layer berdurasi satu detik dan memerlukan video dasar minimal satu detik.

~~~sh
python3 -m pip install -r skills/copy-skills/requirements.txt
python3 skills/copy-skills/scripts/measure.py referensi.mp4 --frame 30 --box 80 120 420 280 --light --threshold 100
python3 skills/copy-skills/scripts/match_font.py referensi.mp4 --frame 30 --box 150 310 232 65 --text Orbit --fonts medium.ttf bold.ttf --sheet work/font.png
python3 skills/copy-skills/scripts/layers.py work/preview.mp4 skills/copy-skills/references/layers.json work/hasil.mp4 --asset photo=foto.png --asset title=bold.ttf
~~~

- **measure.py** mengukur posisi dan ukuran objek yang kontras terhadap latar. Isi `--box` dengan koordinat kiri, atas, lebar dan tinggi dalam piksel. Periksa area yang dipilih agar elemen lain tidak ikut terukur.
- **match_font.py** membandingkan bentuk huruf dan jarak antarhuruf dengan kandidat lokal. Baris pertama gambar hasil adalah sampel referensi. Di bawahnya ada hingga tiga kandidat terbaik. Jika `unstable` bernilai `true`, cek kata atau frame lain. Nama font asli belum tentu bisa dipastikan.
- **layers.py** merender teks dan gambar dengan keyframe, sudut membulat, rotasi, pergeseran horizontal sebagian gambar, sapuan bayangan diagonal, blur dan glow. Gunakan video SDR tegak dengan frame rate konstan, piksel persegi dan waktu mulai nol. Trek audio pertama disalin bila tersedia dan kompatibel dengan MP4. Pratinjau tanpa suara akan tetap tanpa suara. Efek 3D, distorsi kompleks dan mixing audio memerlukan alat lain.

Semua skrip berjalan lokal. Profil menyimpan keputusan editing untuk dipakai kembali tanpa melatih model. Pengaturan privasi aplikasi AI yang kamu pilih tetap berlaku.

## Kontribusi

Jalankan `python3 -B -m unittest discover -s tests -v` dari folder utama. Sertakan contoh sintetis yang dapat diulang ketika melaporkan bug. Hindari mengunggah materi pribadi, transkrip, atau file klien. Lisensi [MIT](LICENSE) berlaku untuk proyek ini. Gunakan aset yang memang boleh kamu gunakan.


Untuk font yang belum cocok, gunakan [panduan pencarian font adaptif](skills/copy-skills/references/font-discovery.md). AI dapat mencari di luar daftar sumber, memeriksa lisensi, dan membandingkan kandidat sebelum memilih. Tidak ada koleksi font atau downloader otomatis bawaan.
