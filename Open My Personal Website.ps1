$projectPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectPath

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  Write-Host "Python is required to start this website locally."
  Write-Host "Install Python, then run this launcher again."
  Read-Host "Press Enter to close"
  exit 1
}

function Test-WebsiteReady {
  param([int]$Port)

  try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 2
    return $response.StatusCode -eq 200
  } catch {
    return $false
  }
}

function Test-LocalBridgeReady {
  param([int]$Port)

  try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/server-status" -UseBasicParsing -TimeoutSec 2
    return ($response.StatusCode -eq 200) -and ($response.Content -like "*personal-site-file-share-server*") -and ($response.Content -like "*`"version`": 3*")
  } catch {
    return $false
  }
}

function Open-WebsiteAndFolder {
  param([int]$Port)

  Start-Process "http://127.0.0.1:$Port/?v=5"
  Write-Host "Your website is running at http://127.0.0.1:$Port/"
  Write-Host "Use the Open folder button on the website to open File Explorer."
}

$port = 4173
$maxPort = 4190

if ((Test-WebsiteReady -Port $port) -and (Test-LocalBridgeReady -Port $port)) {
  Open-WebsiteAndFolder -Port $port
  Read-Host "Press Enter to close"
  exit 0
}

while ($port -le $maxPort) {
  $server = Start-Process `
    -FilePath python `
    -ArgumentList @("local_server.py", $port) `
    -WorkingDirectory $projectPath `
    -WindowStyle Minimized `
    -PassThru

  $ready = $false
  for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 300
    if ((Test-WebsiteReady -Port $port) -and (Test-LocalBridgeReady -Port $port)) {
      $ready = $true
      break
    }
  }

  if ($ready) {
    Open-WebsiteAndFolder -Port $port
    Write-Host "A small Python window may stay open while the website is running."
    Read-Host "Press Enter to close"
    exit 0
  }

  if ($server -and -not $server.HasExited) {
    Stop-Process -Id $server.Id -Force
  }

  $port++
}

Write-Host "The website could not start. Please make sure Python is installed correctly."
Read-Host "Press Enter to close"
