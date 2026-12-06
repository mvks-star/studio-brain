---
type: code
tags: [code, ps1]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-designer/kit/capture-studio.ps1"
lines: 36
---
> Код из `rstudio-skills/roblox-ui-designer/kit/capture-studio.ps1` (2026-12-06, 62ff3a5, 36 строк). Карточка: [[roblox-ui-designer]] · Репозиторий: [[rstudio-skills]]

```powershell
# Capture the Roblox Studio window to a PNG even when other windows cover it (PrintWindow, full content).
# screen_capture (MCP) returns an image but saves no file; use this when you need a file (composites).
# Usage: powershell -File capture-studio.ps1 -Out C:\path\shot.png [-Crop "x,y,w,h"]   (crop in window px)
# Never use CopyFromScreen: if Studio is not in front it captures whatever the owner has open.
param([string]$Out, [string]$Crop = "")
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class StudioWin {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  public struct RECT { public int L, T, R, B; }
}
'@
$p = Get-Process RobloxStudioBeta | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
# a minimized window renders as a tiny title bar: restore it without stealing focus (4 = SW_SHOWNOACTIVATE)
if ([StudioWin]::IsIconic($p.MainWindowHandle)) { [StudioWin]::ShowWindow($p.MainWindowHandle, 4) | Out-Null; Start-Sleep -Milliseconds 1500 }
$r = New-Object StudioWin+RECT
[StudioWin]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
$w = $r.R - $r.L; $h = $r.B - $r.T
$full = New-Object Drawing.Bitmap $w, $h
$g = [Drawing.Graphics]::FromImage($full)
$hdc = $g.GetHdc()
$ok = [StudioWin]::PrintWindow($p.MainWindowHandle, $hdc, 2)  # 2 = PW_RENDERFULLCONTENT
$g.ReleaseHdc($hdc); $g.Dispose()
if (-not $ok) { throw "PrintWindow failed" }
if ($Crop) {
  $c = $Crop.Split(',') | ForEach-Object { [int]$_ }
  $rect = New-Object Drawing.Rectangle $c[0], $c[1], $c[2], $c[3]
  $full.Clone($rect, $full.PixelFormat).Save($Out)
} else { $full.Save($Out) }
$full.Dispose()
$Out
```
