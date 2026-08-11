param(
    [string]$Url = "http://127.0.0.1:8000"
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TestScript = Join-Path $ScriptDir "test_endpoints.py"

py $TestScript --url $Url
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
