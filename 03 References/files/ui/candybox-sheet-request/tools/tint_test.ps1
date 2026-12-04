param([string]$Sheet, [string]$Out)
Add-Type -AssemblyName System.Drawing
$s = [Drawing.Bitmap]::FromFile($Sheet)
function Crop($x, $y, $w, $h) { $s.Clone((New-Object Drawing.Rectangle $x, $y, $w, $h), $s.PixelFormat) }
$blue = Crop 245 381 210 76
$green = Crop 21 381 210 76
$W = $blue.Width; $H = $blue.Height
function Lum($c) { 0.299 * $c.R + 0.587 * $c.G + 0.114 * $c.B }
# 1) grey master: luminance scaled so the average FILL = 235 (near white); highlights clip to white
$sum = 0; $n0 = 0; for ($y = [int]($H*0.3); $y -lt [int]($H*0.7); $y++) { for ($x = [int]($W*0.2); $x -lt [int]($W*0.8); $x++) { $sum += Lum $blue.GetPixel($x, $y); $n0++ } }; $max = ($sum / $n0) * 255 / 235
$grey = New-Object Drawing.Bitmap $W, $H
for ($y = 0; $y -lt $H; $y++) { for ($x = 0; $x -lt $W; $x++) { $v = [int][Math]::Min(255, (Lum $blue.GetPixel($x, $y)) * 255 / $max); $grey.SetPixel($x, $y, [Drawing.Color]::FromArgb($v, $v, $v)) } }
# 2) gradient = per-row colour of the GREEN button divided by the grey's row brightness (what a UIGradient would hold)
$tint = New-Object Drawing.Bitmap $W, $H
$cx0 = [int]($W * 0.3); $cx1 = [int]($W * 0.7)
for ($y = 0; $y -lt $H; $y++) {
  $r = 0; $g = 0; $b = 0; $gl = 0; $n = 0
  for ($x = $cx0; $x -lt $cx1; $x++) { $c = $green.GetPixel($x, $y); $r += $c.R; $g += $c.G; $b += $c.B; $gl += $grey.GetPixel($x, $y).R; $n++ }
  $k = [Math]::Max(1, $gl / $n) / 255
  $gr = [Math]::Min(255, $r / $n / $k); $gg = [Math]::Min(255, $g / $n / $k); $gb = [Math]::Min(255, $b / $n / $k)
  for ($x = 0; $x -lt $W; $x++) { $v = $grey.GetPixel($x, $y).R / 255; $tint.SetPixel($x, $y, [Drawing.Color]::FromArgb([int]($gr * $v), [int]($gg * $v), [int]($gb * $v))) }
}
$sc = 3; $sheetW = ($W * $sc + 20) * 4 + 20; $sheetH = $H * $sc + 70
$o = New-Object Drawing.Bitmap $sheetW, $sheetH
$gfx = [Drawing.Graphics]::FromImage($o); $gfx.Clear([Drawing.Color]::FromArgb(127, 127, 127)); $gfx.InterpolationMode = "NearestNeighbor"
$font = New-Object Drawing.Font ([Drawing.FontFamily]::GenericSansSerif), ([single]16), ([Drawing.FontStyle]::Bold)
$labels = @("1. blue from the sheet", "2. grey master (1 asset)", "3. grey + green gradient", "4. real green from the sheet")
$imgs = @($blue, $grey, $tint, $green)
for ($i = 0; $i -lt 4; $i++) { $x = 20 + $i * ($W * $sc + 20); $gfx.DrawString($labels[$i], $font, [Drawing.Brushes]::White, $x, 10); $gfx.DrawImage($imgs[$i], $x, 45, $W * $sc, $H * $sc) }
$gfx.Dispose(); $o.Save($Out); $Out

