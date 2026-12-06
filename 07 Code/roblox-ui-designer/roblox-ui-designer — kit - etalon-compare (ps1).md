---
type: code
tags: [code, ps1]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/etalon-compare.ps1"
lines: 29
---
> Код из `rstudio-skills/roblox-ui-designer/kit/etalon-compare.ps1` (2026-12-06, 62ff3a5, 29 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```powershell
# Etalon gate composite: ETALON | MINE | OVERLAY 50%  (see etalons/README.md)
# Usage: powershell -File etalon-compare.ps1 -Etalon <png> -Crop "x,y,w,h" -Out <png> [-Label "MINE v2"]
#   Crop = the window's rectangle in the Studio capture, in capture pixels
#   (viewport origin in the capture + AbsolutePosition * DPI scale). Captures Studio itself.
param([string]$Etalon, [string]$Crop, [string]$Out, [string]$Label = "MINE")
Add-Type -AssemblyName System.Drawing
$raw = Join-Path ([IO.Path]::GetDirectoryName($Out)) ("raw-" + [IO.Path]::GetFileName($Out))
powershell -File (Join-Path $PSScriptRoot "capture-studio.ps1") -Out $raw | Out-Null
$c = $Crop.Split(",") | ForEach-Object { [int]$_ }
$src = [Drawing.Bitmap]::FromFile($raw)
$et = [Drawing.Bitmap]::FromFile((Resolve-Path $Etalon).Path)
$W = $et.Width; $H = $et.Height
$mine = New-Object Drawing.Bitmap $W, $H
$g = [Drawing.Graphics]::FromImage($mine); $g.InterpolationMode = "HighQualityBicubic"
$g.DrawImage($src, (New-Object Drawing.Rectangle 0, 0, $W, $H), (New-Object Drawing.Rectangle $c[0], $c[1], $c[2], $c[3]), "Pixel"); $g.Dispose()
$mine.Save(($Out -replace "\.png$", "-mine.png"))
$sheet = New-Object Drawing.Bitmap ($W * 3 + 40), ($H + 40)
$g = [Drawing.Graphics]::FromImage($sheet); $g.Clear([Drawing.Color]::FromArgb(40, 40, 48))
$font = New-Object Drawing.Font ([Drawing.FontFamily]::GenericSansSerif), ([single]13), ([Drawing.FontStyle]::Bold)
$g.DrawString("ETALON", $font, [Drawing.Brushes]::White, 10, 8)
$g.DrawString($Label, $font, [Drawing.Brushes]::White, ($W + 20), 8)
$g.DrawString("OVERLAY 50%", $font, [Drawing.Brushes]::White, ($W * 2 + 30), 8)
$g.DrawImage($et, 10, 30, $W, $H); $g.DrawImage($mine, ($W + 20), 30, $W, $H); $g.DrawImage($et, ($W * 2 + 30), 30, $W, $H)
$cm = New-Object Drawing.Imaging.ColorMatrix; $cm.Matrix33 = 0.5
$ia = New-Object Drawing.Imaging.ImageAttributes; $ia.SetColorMatrix($cm)
$g.DrawImage($mine, (New-Object Drawing.Rectangle ($W * 2 + 30), 30, $W, $H), 0, 0, $W, $H, "Pixel", $ia); $g.Dispose()
$sheet.Save($Out); $src.Dispose(); $et.Dispose(); Remove-Item $raw
$Out
```
