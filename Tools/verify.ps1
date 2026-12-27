$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    if (Get-Command py -ErrorAction SilentlyContinue) { $exe = "py"; $params = @("-3") }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { $exe = "python"; $params = @() }
    else { throw "Python 3.10+ required." }
    & $exe @params -c "import sys; print(sys.version); assert sys.version_info >= (3,10)"
    if ($LASTEXITCODE -ne 0) { throw "Python 3.10+ required." }
    foreach ($file in @("check_levels.py", "test_invalid.py", "check_duel.py", "check_routes.py")) {
        & $exe @params (Join-Path "Tools" $file)
        if ($LASTEXITCODE -ne 0) { throw "$file failed" }
    }
} finally { Pop-Location }
