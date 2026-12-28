$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$BinDir = Join-Path $RepoRoot "bin"
$ZipPath = Join-Path $BinDir "creo9-mcp-win64.zip"
$ExePath = Join-Path $BinDir "creo9-mcp.exe"
$ShaPath = Join-Path $BinDir "creo9-mcp.exe.sha256"

Write-Host "=== Creo-MCP v10.0.0 Setup ===" -ForegroundColor Cyan

if (-not (Test-Path $ExePath)) {
  if (-not (Test-Path $ZipPath)) {
    throw "Missing $ZipPath"
  }
  Write-Host "Extracting bin/creo9-mcp.exe ..."
  Expand-Archive -Path $ZipPath -DestinationPath $BinDir -Force
}

if (Test-Path $ShaPath) {
  $expected = ((Get-Content $ShaPath -TotalCount 1).Trim().Split(" "))[0].ToLower()
  $actual = (Get-FileHash $ExePath -Algorithm SHA256).Hash.ToLower()
  if ($actual -ne $expected) {
    throw "SHA256 mismatch for creo9-mcp.exe! Expected $expected, got $actual"
  }
  Write-Host "Verified creo9-mcp.exe SHA256 OK." -ForegroundColor Green
}

# Detect Creo path purely technically
$creoFound = $env:CREO_DIR
if (-not $creoFound) {
  foreach ($drv in @("D","C","E","F")) {
    foreach ($base in @("${drv}:\PTC", "${drv}:\Program Files\PTC")) {
      if (Test-Path $base) {
        $hit = Get-ChildItem $base -Directory -Filter "Creo *" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
        if ($hit) { $creoFound = $hit.FullName; break }
      }
    }
    if ($creoFound) { break }
  }
}
if (-not $creoFound) { $creoFound = "D:/PTC/Creo 9.0.0.0" }
$creoSlash = $creoFound.Replace("\", "/")
$exeSlash = $ExePath.Replace("\", "/")

Write-Host ""
Write-Host "MCP Server Ready! Add to your AI client config:" -ForegroundColor Green
Write-Host ""
Write-Host "--- Codex (~/.codex/config.toml) ---" -ForegroundColor Yellow
Write-Host "[mcp_servers.creo9]"
Write-Host "command = `"$exeSlash`""
Write-Host "env = { CREO_DIR = `"$creoSlash`" }"
Write-Host ""
Write-Host "--- Claude Code / Cursor / Antigravity (mcp_config.json) ---" -ForegroundColor Yellow
Write-Host "{ `"mcpServers`": { `"creo9-mcp`": { `"command`": `"$exeSlash`", `"env`": { `"CREO_DIR`": `"$creoSlash`", `"CREO9_CONNECT_MODE`": `"GUI`" } } } }"
