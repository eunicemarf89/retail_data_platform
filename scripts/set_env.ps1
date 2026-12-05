# Load the variables in .env into your current PowerShell window.
# Use (from the project folder):   . .\scripts\set_env.ps1
Get-Content "$PSScriptRoot\..\.env" | ForEach-Object {
    $line = $_.Trim()
    if ($line -and -not $line.StartsWith("#") -and $line.Contains("=")) {
        $name, $value = $line.Split("=", 2)
        Set-Item -Path "Env:$($name.Trim())" -Value $value.Trim()
    }
}
Write-Host "Loaded .env into this PowerShell window."
