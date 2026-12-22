<p align="center">
  <img src="docs/assets/hero.id.svg" width="900" alt="Copy Skills — Pelajari gaya editingnya. Ceritakan kisahmu sendiri." />
</p>

<h1 align="center">Copy Skills</h1>

<p align="center">
  <a href="skills/copy-skills/version.json"><code>v0.16.4 · development</code></a> &nbsp;·&nbsp;
  <a href="LICENSE">MIT</a> &nbsp;·&nbsp;
  <a href="https://agentskills.io/specification">Agent Skills</a>
</p>

<p align="center">
  <a href="#mulai">Mulai</a> ·
  <a href="docs/README.md">Dokumentasi</a> ·
  <a href="skills/copy-skills/SKILL.md">SKILL.md</a> ·
  <a href="README.md">English</a>
</p>

---

Copy Skills adalah skill AI portabel untuk mempelajari gaya editing video referensi, kemudian mengadaptasi tekniknya ke footage, foto, atau motion graphics baru. Karakter referensi dipertahankan tanpa memaksakan aset, audio, atau struktur adegan yang sama.

> [!IMPORTANT]
> **Versi pengembangan, belum siap distribusi.** Penahanan keamanan, distribusi dan blind test independen v0.16.1 masih berlaku. Baca [audit keamanan](evals/technical-security.md), [kesiapan lingkungan](evals/environment-readiness.md) dan [kriteria rilis](evals/release-checklist.md) sebelum deployment atau penggunaan media tak tepercaya.

## Mulai

Berikan [folder skill lengkap](skills/copy-skills) kepada AI yang dapat membaca file (atau link repository jika dapat diakses), lalu lampirkan bahan. Membaca link tidak memasang skill secara permanen.

> Gunakan Copy Skills. Video A sebagai referensi style editing, video B sebagai sumber audio, dan gambar lainnya sebagai aset serta referensi visual. Sesuaikan edit dengan brief dan verifikasi hasil render.

Jika hanya ingin analisis, lampirkan satu video dan minta profil gaya yang bisa digunakan kembali.

### Instalasi opsional

Dengan [Agent Skills CLI](https://github.com/vercel-labs/skills) (memerlukan Node.js dan npm):

```sh
npx skills add jawirdev/copy-skills --skill copy-skills
```

Untuk penggunaan manual, salin seluruh folder `skills/copy-skills/` ke lokasi skill sesuai dokumentasi agent. Jika GitHub tidak dapat diakses, [unduh ZIP repository](https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip). Baca [panduan mulai](skills/copy-skills/references/start.md) dan [bukti kompatibilitas](evals/compatibility.md). Gunakan revisi yang sudah ditinjau; alur lengkap membutuhkan akses media dan alat eksekusi.

## Cara kerja

<p align="center"><img src="docs/assets/workflow.svg" width="820" alt="Analisis bukti referensi, adaptasi profil gaya ke brief, lalu render dan verifikasi hasil." /></p>

| Mode | Hasil |
| --- | --- |
| Study | Analisis berbasis waktu dan `style.json` jika timing tersedia |
| Apply | Timeline, preview atau hasil render sesuai kemampuan host |
| Compare | Observasi dan teknik terpilih dari setiap referensi |
| Original | Edit atau rencana baru dari brief tanpa klaim meniru referensi |
| Review | Perbedaan, koreksi yang didukung bukti, dan verifikasi hasil |

## Kemampuan editing

| Area | Pendekatan |
| --- | --- |
| Visual | Komposisi, tipografi, warna, efek dan desain aset |
| Motion dan pacing | Gerak kamera, kontinuitas layer, easing, batas audio dan adegan independen |
| Audio | Estimasi beat/cue, pemeriksaan timing dan finishing lokal |
| Adaptasi | Faithful, adaptive (default), atau creative |
| Produksi | Helper 2D lokal dan proyek Remotion/HyperFrames opsional yang telah ditinjau |
| Kualitas | Pemeriksaan frame, pemulihan render dan review visual/audio jika dapat diakses |

Helper bawaan bukan model video generatif atau editor 3D lengkap. Renderer eksternal membutuhkan alat kompatibel yang telah terpasang dan persetujuan eksplisit. Tidak ada art style wajib. Kualitas lintas agent dan peningkatan visual belum tervalidasi secara independen.

## Struktur repository

```text
copy-skills/
├── skills/copy-skills/    # Paket skill portabel
│   ├── SKILL.md           # Instruksi utama AI
│   ├── references/       # Panduan dan contoh profil
│   ├── scripts/          # Helper lokal opsional
│   ├── agents/           # Konfigurasi agent
│   └── version.json      # Manifest versi
├── docs/                 # Navigasi dan panduan lengkap
├── evals/                # Bukti, evaluasi dan kriteria rilis
├── tests/                # Tes regresi dan portabilitas
└── .github/workflows/    # CI
```

**Untuk AI:** mulai dari [SKILL.md](skills/copy-skills/SKILL.md), baca hanya referensi yang relevan, dan pertahankan folder skill secara utuh. [Indeks dokumentasi](docs/README.md) memetakan tugas ke panduan. Untuk pemeliharaan repository, baca [AGENTS.md](AGENTS.md).

## Dokumentasi

| Mulai dari | Isi |
| --- | --- |
| [Panduan lengkap](docs/guide.id.md) | Instalasi, contoh prompt, perintah helper dan keterbatasan |
| [English guide](docs/guide.md) | Dokumentasi lengkap bahasa Inggris |
| [Pembaruan](skills/copy-skills/references/updates.md) | Pemeriksaan versi eksplisit dan penggunaan offline |
| [Evaluasi dan kompatibilitas](evals/README.md) | Bukti tes, batasan dan rencana evaluasi |
| [Kontribusi](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | Alur pengembangan dan riwayat versi |

Jaga footage privat, transkrip, profil dan hasil proyek di luar kontribusi publik. Gunakan aset yang diizinkan.

---

## Kreator

<p align="center">
  <img src="docs/assets/sketch-cat.webp" width="180" alt="Ilustrasi sketsa kucing tidur di dekat tumpukan buku." />
</p>

<p align="center">
  <a href="https://www.instagram.com/raka_budi_s/"><img src="docs/assets/instagram.svg" width="190" alt="Instagram @raka_budi_s" /></a>
  <a href="https://www.tiktok.com/@jawirdesigner"><img src="docs/assets/tiktok.svg" width="190" alt="TikTok @jawirdesigner" /></a>
</p>

<p align="center"><a href="https://www.instagram.com/raka_budi_s/">Instagram</a> · <a href="https://www.tiktok.com/@jawirdesigner">TikTok</a></p>

<p align="center">Dibuat oleh <a href="https://github.com/jawirdev">jawirdev</a> · <a href="LICENSE">Lisensi MIT</a></p>
