$projectPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Start-Process explorer.exe $projectPath
