param([string]$Dir, [string]$Rects, [string]$OutDir)
Add-Type -AssemblyName System.Drawing
$groups = [ordered]@{
  "1-windows"  = @{ Title = "BESPOKE DEFAULT (Catch the Artist) - WINDOWS, POPUPS, NOTIFICATIONS"; Match = "^(WINDOW|POPUP|NOTIFICATION|TOAST)" }
  "2-cards"    = @{ Title = "BESPOKE DEFAULT (Catch the Artist) - CARDS, ROWS, PANELS"; Match = "^(CARD|ROW|PANEL)" }
  "3-buttons"  = @{ Title = "BESPOKE DEFAULT (Catch the Artist) - BUTTONS, TABS, TOGGLES"; Match = "^(BTN|TAB|TOGGLE)" }
  "4-hud"      = @{ Title = "BESPOKE DEFAULT (Catch the Artist) - HUD, TOOLBARS, TIMERS, BARS"; Match = "^(HUD|TOOLS|COLOR|TIMER|BAR|TOP)" }
}
$items = Get-Content $Rects | Where-Object { $_ -match "\|" } | ForEach-Object {
  $p = $_.Split("|"); [pscustomobject]@{ Page = [int]$p[0]; Name = $p[1]; X = [int]$p[2]; Y = [int]$p[3]; W = [int]$p[4]; H = [int]$p[5] }
}
$font = New-Object Drawing.Font ([Drawing.FontFamily]::GenericSansSerif), ([single]13), ([Drawing.FontStyle]::Bold)
$big = New-Object Drawing.Font ([Drawing.FontFamily]::GenericSansSerif), ([single]22), ([Drawing.FontStyle]::Bold)
$yellow = New-Object Drawing.SolidBrush ([Drawing.Color]::FromArgb(255, 255, 240, 150))
foreach ($key in $groups.Keys) {
  $grp = $groups[$key]; $sel = $items | Where-Object { $_.Name -match $grp.Match }
  $SW = 1800; $pad = 16; $x = $pad; $y = 50; $rowH = 0; $place = @()
  foreach ($it in $sel) {
    $s = if ($it.W -gt 900) { 0.55 } elseif ($it.W -lt 120 -and $it.H -lt 120) { 2.0 } elseif ($it.W -lt 300 -and $it.H -lt 60) { 1.6 } else { 1.25 }
    $w = [int]($it.W * $s); $h = [int]($it.H * $s)
    if ($w -gt $SW - 2 * $pad) { $s = ($SW - 2 * $pad) / $it.W; $w = [int]($it.W * $s); $h = [int]($it.H * $s) }
    $cw = [Math]::Max($w, 170)
    if ($x + $cw -gt $SW - $pad) { $x = $pad; $y += $rowH + 34; $rowH = 0 }
    $place += [pscustomobject]@{ It = $it; X = $x; Y = $y + 18; W = $w; H = $h }
    $x += $cw + 22; $rowH = [Math]::Max($rowH, $h)
  }
  $SH = $y + $rowH + 40
  $bmp = New-Object Drawing.Bitmap $SW, $SH
  $g = [Drawing.Graphics]::FromImage($bmp); $g.Clear([Drawing.Color]::FromArgb(58, 74, 92)); $g.InterpolationMode = "HighQualityBicubic"
  $g.DrawString($grp.Title, $big, [Drawing.Brushes]::White, $pad, 12)
  $cache = @{}
  foreach ($pl in $place) {
    $it = $pl.It
    if (-not $cache[$it.Page]) { $cache[$it.Page] = [Drawing.Bitmap]::FromFile((Join-Path $Dir "p$($it.Page).png")) }
    $g.DrawString(($it.Name -replace "^[A-Z]+ ", ""), $font, $yellow, $pl.X, $pl.Y - 18)
    $g.DrawImage($cache[$it.Page], (New-Object Drawing.Rectangle $pl.X, $pl.Y, $pl.W, $pl.H), (New-Object Drawing.Rectangle $it.X, $it.Y, $it.W, $it.H), "Pixel")
  }
  $cache.Values | ForEach-Object { $_.Dispose() }
  $g.Dispose(); $out = Join-Path $OutDir "bespoke-$key.png"; $bmp.Save($out); $bmp.Dispose(); $out
}
