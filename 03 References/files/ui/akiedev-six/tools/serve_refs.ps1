# Serve reference images (ref-*.png only) to the browser pane so a page can attach them. CORS open, localhost only.
param([string]$Dir, [int]$Port = 8766, [int]$Minutes = 20)
$l = New-Object Net.HttpListener
$l.Prefixes.Add("http://localhost:$Port/")
$l.Start()
$end = (Get-Date).AddMinutes($Minutes)
while ((Get-Date) -lt $end) {
  $task = $l.GetContextAsync()
  while (-not $task.Wait(500)) { if ((Get-Date) -ge $end) { break } }
  if (-not $task.IsCompleted) { break }
  $ctx = $task.Result
  $ctx.Response.AddHeader("Access-Control-Allow-Origin", "*")
  $ctx.Response.AddHeader("Access-Control-Allow-Private-Network", "true")
  $name = [IO.Path]::GetFileName($ctx.Request.Url.AbsolutePath)
  $file = Join-Path $Dir $name
  if ($ctx.Request.HttpMethod -eq "OPTIONS") { $ctx.Response.StatusCode = 204 }
  elseif ($name -like "ref-*.png" -and (Test-Path $file)) {
    $bytes = [IO.File]::ReadAllBytes($file)
    $ctx.Response.ContentType = "image/png"
    $ctx.Response.OutputStream.Write($bytes, 0, $bytes.Length)
  } else { $ctx.Response.StatusCode = 404 }
  $ctx.Response.Close()
}
$l.Stop()
