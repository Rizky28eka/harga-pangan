# CI dan CD

## CI
`.github/workflows/ci.yml` berjalan pada setiap push ke `main` dan pull request: ruff, pengecekan format, dan pytest.
Merah berarti jangan digabung; perbaiki dulu.

## CD berbasis tag
`.github/workflows/release.yml` aktif saat tag `v*` didorong, atau manual lewat
`workflow_dispatch` dengan input `dry_run` (bawaan `true`).

- Job `detect` memeriksa berkas manifest (`pyproject.toml`); job build hanya jalan bila manifestnya ada.
  Tanpa manifest, semua job build dilewati dan workflow tetap hijau.
- Artefak: wheel dan sdist paket Python (kode dan konfigurasi saja) setelah `pytest` lulus.
- Job `release` hanya jalan untuk tag dengan `dry_run` bukan `true`, memakai `gh release create --generate-notes`.
- Rahasia, kunci SSH, dan penandatanganan tidak dipakai. Dataset dan bobot model tidak masuk rilis.

## Membuat rilis
1. Pastikan CI di `main` hijau.
2. Uji tanpa rilis: `gh workflow run release.yml -f dry_run=true`.
3. Beri tag dan dorong: `git tag v0.1.0 && git push origin v0.1.0`.
4. Rilis muncul di halaman Releases dengan catatan otomatis dan artefak terlampir.
