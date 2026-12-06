---
type: code
tags: [code, ps1]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/replicate-mode/scripts/capture_studio.ps1"
lines: 92
---
> Код из `rstudio-skills/replicate-mode/scripts/capture_studio.ps1` (2026-12-06, 62ff3a5, 92 строк). Карточка: [[replicate-mode]] · Репозиторий: [[rstudio-skills]]

```powershell
param(
  [Parameter(Mandatory)][string]$Out,
  # workspace.CurrentCamera.ViewportSize as "WxH" (from execute_luau). Given: crop to the 3D viewport. Omitted: whole Studio window.
  [string]$Viewport,
  # Optional reference aspect (width / height, e.g. 1.7778). With -Viewport: resize Studio's window so the viewport has exactly this
  # aspect, capture, then put the window back. Fixes viewports narrower or wider than the reference, for 2D UI and 3D alike.
  [double]$Aspect = 0
)
# Saves a PNG of Roblox Studio even if other windows cover it.
# PrintWindow with PW_RENDERFULLCONTENT (2) asks Studio to render itself; a plain screen copy grabs whatever window is on top.
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices;
public class StudioCap {
  public delegate bool CB(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, CB cb, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int ht, bool repaint);
  public struct Rect { public int Left, Top, Right, Bottom; }
  public static List<IntPtr> ChildrenSized(IntPtr p, int w, int h) {
    var o = new List<IntPtr>();
    EnumChildWindows(p, (c, l) => { Rect r; if (IsWindowVisible(c) && GetWindowRect(c, out r) && r.Right - r.Left == w && r.Bottom - r.Top == h) o.Add(c); return true; }, IntPtr.Zero);
    return o;
  }
}
"@
function Rect-Of([IntPtr]$h) { $r = New-Object StudioCap+Rect; [StudioCap]::GetWindowRect($h, [ref]$r) | Out-Null; $r }
[StudioCap]::SetProcessDPIAware() | Out-Null
$p = Get-Process RobloxStudioBeta -ErrorAction Stop | Where-Object MainWindowHandle -ne 0 | Select-Object -First 1
if (-not $p) { throw "Roblox Studio window not found" }
$main = $p.MainWindowHandle
$wasIconic = [StudioCap]::IsIconic($main)
if ($wasIconic) { [StudioCap]::ShowWindow($main, 9) | Out-Null; Start-Sleep -Milliseconds 1200 }  # minimized: PrintWindow would return a 160x28 title bar
$vpHandle = [IntPtr]::Zero
if ($Viewport) {
  $vw, $vh = $Viewport -split 'x' | ForEach-Object { [int][math]::Round([double]$_) }
  $kids = [StudioCap]::ChildrenSized($main, $vw, $vh)
  if ($kids.Count -eq 0) { throw "No Studio child window is ${vw}x${vh}; re-read ViewportSize (the window may have been resized or DPI-scaled)" }
  $vpHandle = $kids[$kids.Count - 1]  # innermost match (EnumChildWindows lists parents first)
}
if ($Aspect -gt 0 -and -not $Viewport) { throw "-Aspect needs -Viewport" }
$restore = $null
try {
  if ($Aspect -gt 0) {
    # Measure at the current (often maximized) size, so the resized viewport keeps that resolution.
    $win = Rect-Of $main; $vp = Rect-Of $vpHandle
    $cw = ($win.Right - $win.Left) - ($vp.Right - $vp.Left); $ch = ($win.Bottom - $win.Top) - ($vp.Bottom - $vp.Top)
    $wasMax = [StudioCap]::IsZoomed($main)
    $restore = @{ Max = $wasMax; Rect = $null }
    if ($wasMax) { [StudioCap]::ShowWindow($main, 9) | Out-Null; Start-Sleep -Milliseconds 300 }  # SW_RESTORE
    $restore.Rect = Rect-Of $main
    $curW = $vp.Right - $vp.Left; $curH = $vp.Bottom - $vp.Top
    if ($curW / $curH -gt $Aspect) { $newW = [int][math]::Round($curH * $Aspect); $newH = $curH } else { $newW = $curW; $newH = [int][math]::Round($curW / $Aspect) }
    [StudioCap]::MoveWindow($main, $win.Left, $win.Top, $newW + $cw, $newH + $ch, $true) | Out-Null
    Start-Sleep -Milliseconds 800  # let Studio re-layout and render a frame at the new size
  }
  $win = Rect-Of $main
  $w = $win.Right - $win.Left; $h = $win.Bottom - $win.Top
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $hdc = $g.GetHdc()
  $ok = [StudioCap]::PrintWindow($main, $hdc, 2)
  $g.ReleaseHdc($hdc); $g.Dispose()
  if (-not $ok) { $bmp.Dispose(); throw "PrintWindow failed" }
  if ($vpHandle -ne [IntPtr]::Zero) {
    $k = Rect-Of $vpHandle
    $cw2 = $k.Right - $k.Left; $ch2 = $k.Bottom - $k.Top
    $crop = $bmp.Clone((New-Object System.Drawing.Rectangle ($k.Left - $win.Left), ($k.Top - $win.Top), $cw2, $ch2), $bmp.PixelFormat)
    $bmp.Dispose(); $bmp = $crop; $w = $cw2; $h = $ch2
  }
  # Studio may refuse the resize (minimum window size, small screen); never save a wrongly shaped image.
  if ($Aspect -gt 0 -and [math]::Abs($w / $h - $Aspect) -gt 0.01) { $bmp.Dispose(); throw "viewport is ${w}x${h}, not aspect $Aspect" }
  # .NET resolves relative paths against the process directory, not PowerShell's current folder.
  $Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
  $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
  "$Out ${w}x${h}"
} finally {
  if ($restore) {
    $r = $restore.Rect
    if ($r) { [StudioCap]::MoveWindow($main, $r.Left, $r.Top, $r.Right - $r.Left, $r.Bottom - $r.Top, $true) | Out-Null }
    if ($restore.Max) { [StudioCap]::ShowWindow($main, 3) | Out-Null }  # SW_MAXIMIZE
  }
  if ($wasIconic) { [StudioCap]::ShowWindow($main, 6) | Out-Null }  # SW_MINIMIZE back
}
```
