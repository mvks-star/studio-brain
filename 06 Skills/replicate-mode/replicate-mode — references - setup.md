---
type: source
tags: [snapshot, replicate-mode]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/references/setup.md"
---
> Снимок `rstudio-skills/replicate-mode/references/setup.md` (2026-12-06, 62ff3a5). Правки — в репозитории, сюда только переснимать. Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

# Setup on a new PC (owner's way, 2026-12-05)

The python.org MSI installer failed under Claude Code's sandbox (`0x80070003`, the MSI service can't see the cache).
The official NuGet build works without an installer.

1. Download `https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg` (14.5 MB). Unzip it with
   `[IO.Compression.ZipFile]::ExtractToDirectory`, because Expand-Archive refuses `.nupkg`. Move `tools\` to
   `%LOCALAPPDATA%\Programs\Python312`.
2. Check `Get-AuthenticodeSignature` on `python.exe` and `python312.dll`. Both must be **Valid** and signed by
   Python Software Foundation. pip's own launcher stubs (`t64.exe`, `w64.exe`...) are unsigned by design.
3. Download the wheels: `python -I -m pip download numpy Pillow opencv-python --only-binary=:all: -d wheels --index-url https://pypi.org/simple`.
4. Compare each wheel's SHA256 with `https://pypi.org/pypi/<name>/<version>/json` (`urls[].digests.sha256`). All must
   match.
5. Install offline: `python -I -m pip install --no-index --find-links wheels numpy Pillow opencv-python`.
6. Run `python -X utf8 -I scripts\selftest.py`. It must end with `SELFTEST PASS`.

Versions verified on 2026-12-05: Python 3.12.10, numpy 2.5.5, Pillow 13.0.0, opencv-python 5.1.0.95.
