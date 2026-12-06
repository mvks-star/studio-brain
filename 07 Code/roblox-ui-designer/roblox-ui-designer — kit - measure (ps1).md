---
type: code
tags: [code, ps1]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/measure.ps1"
lines: 42
---
> Код из `rstudio-skills/roblox-ui-designer/kit/measure.ps1` (2026-12-06, 62ff3a5, 42 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```powershell
# Reference measuring tool (no Python needed). Windows PowerShell 5.1 + System.Drawing.
# Usage:
#   . .\measure.ps1
#   Col  img.jpg  x  y0 y1 [step]   -> pixel colours down a vertical line   (strokes, gradients, shadows)
#   Row  img.jpg  y  x0 x1 [step]   -> pixel colours along a horizontal line
#   Px   img.jpg  x  y               -> one pixel
#   Runs img.jpg  x  y0 y1 [tol] [-Horizontal]
#        -> collapses a line into runs of similar colour: "start-end (len px) #HEX"
#           = stroke thickness, header height, gaps, shadow offset, in one call
#   Size img.jpg                     -> width x height
# Convert px to scale fractions by dividing by the window's px size (not the screenshot's).
Add-Type -AssemblyName System.Drawing

function Hex($c) { '#{0:X2}{1:X2}{2:X2}' -f $c.R, $c.G, $c.B }
function Open($f) { [Drawing.Bitmap]::FromFile((Resolve-Path $f).Path) }

function Size($f) { $b = Open $f; "$($b.Width) x $($b.Height)"; $b.Dispose() }
function Px($f, $x, $y) { $b = Open $f; Hex $b.GetPixel($x, $y); $b.Dispose() }

function Col($f, $x, $y0, $y1, $step = 1) {
    $b = Open $f; $o = @()
    for ($y = $y0; $y -le $y1; $y += $step) { $o += ('{0}:{1}' -f $y, (Hex $b.GetPixel($x, $y))) }
    $b.Dispose(); $o -join ' '
}
function Row($f, $y, $x0, $x1, $step = 1) {
    $b = Open $f; $o = @()
    for ($x = $x0; $x -le $x1; $x += $step) { $o += ('{0}:{1}' -f $x, (Hex $b.GetPixel($x, $y))) }
    $b.Dispose(); $o -join ' '
}
function Runs($f, $at, $from, $to, $tol = 40, [switch]$Horizontal) {
    $b = Open $f; $runs = @(); $start = $from; $prev = $null
    for ($i = $from; $i -le $to; $i++) {
        $c = if ($Horizontal) { $b.GetPixel($i, $at) } else { $b.GetPixel($at, $i) }
        if ($prev -and ([math]::Abs($c.R - $prev.R) + [math]::Abs($c.G - $prev.G) + [math]::Abs($c.B - $prev.B)) -gt $tol) {
            $runs += ('{0}-{1} ({2}px) {3}' -f $start, ($i - 1), ($i - $start), (Hex $prev)); $start = $i
        }
        $prev = $c
    }
    $runs += ('{0}-{1} ({2}px) {3}' -f $start, $to, ($to - $start + 1), (Hex $prev))
    $b.Dispose(); $runs
}
```
