# GitHub Actions (opsional)

File workflow ini TIDAK dipush karena token repo hanya punya scope `repo`.
Kalau nanti token punya scope `workflow`: rename file jadi `update-and-deploy.yml`, taruh di `.github/workflows/`, push, lalu enable Pages dengan build_type=workflow.
