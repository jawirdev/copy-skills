<p align="center">
  <img src="docs/assets/hero.id.svg" width="100%" alt="Copy Skills — Pelajari gaya editingnya. Ceritakan kisahmu sendiri." />
</p>

<h1 align="center">Copy Skills</h1>

<p align="center">
  <a href="skills/copy-skills/version.json"><img src="https://img.shields.io/badge/versi-0.16.4_dev-d3293b?style=for-the-badge&amp;labelColor=242428" alt="versi 0.16.4 dev" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-242428?style=for-the-badge&amp;labelColor=242428" alt="license MIT" /></a>
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/spec-Agent_Skills-242428?style=for-the-badge&amp;labelColor=242428" alt="spec Agent Skills" /></a>
</p>

<p align="center">
  <a href="https://github.com/jawirdev"><img src="https://img.shields.io/badge/GitHub-JawirDev-242428?style=for-the-badge&amp;labelColor=242428&amp;logo=github&amp;logoColor=white" alt="GitHub JawirDev" /></a>
  <a href="https://www.instagram.com/raka_budi_s/"><img src="https://img.shields.io/badge/Instagram-raka__budi__s-242428?style=for-the-badge&amp;labelColor=242428&amp;logo=instagram&amp;logoColor=white" alt="Instagram raka budi s" /></a>
  <a href="https://www.tiktok.com/@jawirdesigner"><img src="https://img.shields.io/badge/TikTok-jawirdesigner-242428?style=for-the-badge&amp;labelColor=242428&amp;logo=tiktok&amp;logoColor=white" alt="TikTok jawirdesigner" /></a>
</p>

<p align="center">
  <a href="#overview">Tentang Copy Skills</a> · <a href="#start">Mulai</a> · <a href="#workflow">Cara kerja</a> · <a href="#capabilities">Kemampuan editing</a> · <a href="#repository">Struktur repository</a> · <a href="#docs">Dokumentasi</a> · <a href="README.md">English</a>
</p>

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="overview"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/overview.id.dark.svg" />
  <img src="docs/assets/sections/overview.id.light.svg" width="900" alt="Tentang Copy Skills" />
</picture></h2>

Copy Skills adalah skill AI portabel untuk mempelajari gaya editing video referensi, kemudian mengadaptasi tekniknya ke footage, foto, atau motion graphics baru. Karakter referensi dipertahankan tanpa memaksakan aset, audio, atau struktur adegan yang sama.

> [!IMPORTANT]
> **Versi pengembangan, belum siap distribusi.** Penahanan keamanan, distribusi dan blind test independen v0.16.1 masih berlaku. Baca [audit keamanan](evals/technical-security.md), [kesiapan lingkungan](evals/environment-readiness.md) dan [kriteria rilis](evals/release-checklist.md) sebelum deployment atau penggunaan media tak tepercaya.

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="start"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/start.id.dark.svg" />
  <img src="docs/assets/sections/start.id.light.svg" width="900" alt="Mulai" />
</picture></h2>

Berikan [folder skill lengkap](skills/copy-skills) kepada AI yang dapat membaca file (atau link repository jika dapat diakses), lalu lampirkan bahan. Membaca link tidak memasang skill secara permanen.

> Gunakan Copy Skills. Video A sebagai referensi style editing, video B sebagai sumber audio, dan gambar lainnya sebagai aset serta referensi visual. Sesuaikan edit dengan brief dan verifikasi hasil render.

Jika hanya ingin analisis, lampirkan satu video dan minta profil gaya yang bisa digunakan kembali.

### Instalasi opsional

Dengan [Agent Skills CLI](https://github.com/vercel-labs/skills) (memerlukan Node.js dan npm):

```sh
npx skills add jawirdev/copy-skills --skill copy-skills
```

<details>
<summary><strong>Instalasi manual, penggunaan offline, dan batas host</strong></summary>

Untuk penggunaan manual, salin seluruh folder `skills/copy-skills/` ke lokasi skill sesuai dokumentasi agent. Jika GitHub tidak dapat diakses, [unduh ZIP repository](https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip). Baca [panduan mulai](skills/copy-skills/references/start.md) dan [bukti kompatibilitas](evals/compatibility.md). Gunakan revisi yang sudah ditinjau; alur lengkap membutuhkan akses media dan alat eksekusi.

</details>

<p align="center">
  <a href="https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip"><img src="https://img.shields.io/badge/Unduh-ZIP-d3293b?style=for-the-badge&amp;labelColor=242428" alt="Unduh ZIP" /></a>
  <a href="skills/copy-skills/SKILL.md"><img src="https://img.shields.io/badge/Buka-SKILL.md-242428?style=for-the-badge&amp;labelColor=242428" alt="Buka SKILL.md" /></a>
  <a href="docs/guide.id.md"><img src="https://img.shields.io/badge/Baca-Panduan-242428?style=for-the-badge&amp;labelColor=242428" alt="Baca Panduan" /></a>
</p>

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="workflow"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/workflow.id.dark.svg" />
  <img src="docs/assets/sections/workflow.id.light.svg" width="900" alt="Cara kerja" />
</picture></h2>

<p align="center"><img src="docs/assets/workflow.svg" width="820" alt="Analisis bukti referensi, adaptasi profil gaya ke brief, lalu render dan verifikasi hasil." /></p>

| Mode | Hasil |
| --- | --- |
| Study | Analisis berbasis waktu dan `style.json` jika timing tersedia |
| Apply | Timeline, preview atau hasil render sesuai kemampuan host |
| Compare | Observasi dan teknik terpilih dari setiap referensi |
| Original | Edit atau rencana baru dari brief tanpa klaim meniru referensi |
| Review | Perbedaan, koreksi yang didukung bukti, dan verifikasi hasil |

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="capabilities"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/capabilities.id.dark.svg" />
  <img src="docs/assets/sections/capabilities.id.light.svg" width="900" alt="Kemampuan editing" />
</picture></h2>

| Area | Pendekatan |
| --- | --- |
| Visual | Komposisi, tipografi, warna, efek dan desain aset |
| Motion dan pacing | Gerak kamera, kontinuitas layer, easing, batas audio dan adegan independen |
| Audio | Estimasi beat/cue, pemeriksaan timing dan finishing lokal |
| Adaptasi | Faithful, adaptive (default), atau creative |
| Produksi | Helper 2D lokal dan proyek Remotion/HyperFrames opsional yang telah ditinjau |
| Kualitas | Pemeriksaan frame, pemulihan render dan review visual/audio jika dapat diakses |

<details>
<summary><strong>Batas kemampuan dan status validasi</strong></summary>

Helper bawaan bukan model video generatif atau editor 3D lengkap. Renderer eksternal membutuhkan alat kompatibel yang telah terpasang dan persetujuan eksplisit. Tidak ada art style wajib. Kualitas lintas agent dan peningkatan visual belum tervalidasi secara independen.

</details>

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="repository"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/repository.id.dark.svg" />
  <img src="docs/assets/sections/repository.id.light.svg" width="900" alt="Struktur repository" />
</picture></h2>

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

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

<a name="docs"></a>
<h2><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sections/docs.id.dark.svg" />
  <img src="docs/assets/sections/docs.id.light.svg" width="900" alt="Dokumentasi" />
</picture></h2>

| Mulai dari | Isi |
| --- | --- |
| [Panduan lengkap](docs/guide.id.md) | Instalasi, contoh prompt, perintah helper dan keterbatasan |
| [English guide](docs/guide.md) | Dokumentasi lengkap bahasa Inggris |
| [Pembaruan](skills/copy-skills/references/updates.md) | Pemeriksaan versi eksplisit dan penggunaan offline |
| [Evaluasi dan kompatibilitas](evals/README.md) | Bukti tes, batasan dan rencana evaluasi |
| [Kontribusi](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | Alur pengembangan dan riwayat versi |

Jaga footage privat, transkrip, profil dan hasil proyek di luar kontribusi publik. Gunakan aset yang diizinkan.

<p align="center"><img src="docs/assets/divider.svg" width="100%" alt="" /></p>

## Kreator

<p align="center">
  <img src="docs/assets/sketch-cat.webp" width="180" alt="Ilustrasi sketsa kucing tidur di dekat tumpukan buku." />
</p>

<p align="center">
  <a href="https://www.instagram.com/raka_budi_s/"><img src="docs/assets/instagram.svg" width="190" alt="Instagram @raka_budi_s" /></a>
  <a href="https://www.tiktok.com/@jawirdesigner"><img src="docs/assets/tiktok.svg" width="190" alt="TikTok @jawirdesigner" /></a>
</p>

<p align="center">Dibuat oleh <a href="https://github.com/jawirdev">jawirdev</a> · <a href="LICENSE">Lisensi MIT</a></p>
