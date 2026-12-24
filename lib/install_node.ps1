# =====================================================================
#  관리자 창 없는 휴대용 Node.js 설치 (대시보드와 검은 창 메뉴 공용)
#  공식 zip 을 받아 SHA-256 을 확인한 뒤 사용자 폴더에 풀고 사용자 PATH 에만 등록.
#  인코딩: UTF-8 (BOM), 줄바꿈: CRLF
# =====================================================================
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
try { [Console]::OutputEncoding = New-Object Text.UTF8Encoding($false) } catch {}
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$Needs = 22

function Get-Json([string]$url) { return (Invoke-RestMethod -Uri $url -TimeoutSec 30) }
function Get-Text([string]$url) { return [string](Invoke-RestMethod -Uri $url -TimeoutSec 30) }
function Save-File([string]$url, [string]$path) { Invoke-WebRequest -Uri $url -OutFile $path -TimeoutSec 600 -UseBasicParsing }

function Get-MachinePath { return [string][Environment]::GetEnvironmentVariable('Path', 'Machine') }

# REG_EXPAND_SZ 를 그대로 유지해서 %USERPROFILE% 같은 값이 풀려 버리지 않게 합니다.
function Set-UserPathFirst([string]$nodeDir, [string]$oldRoot) {
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
    try {
        $cur = [string]$key.GetValue('Path', '', [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
        $keep = @($cur -split ';' | Where-Object { $_ -and ($_ -notlike ($oldRoot + '\*')) })
        $key.SetValue('Path', ((@($nodeDir) + $keep) -join ';'), [Microsoft.Win32.RegistryValueKind]::ExpandString)
    } finally { $key.Close() }
    # 다른 창들이 변경을 알아차리도록 알림
    [Environment]::SetEnvironmentVariable('VKIT_REFRESH', '1', 'User')
    [Environment]::SetEnvironmentVariable('VKIT_REFRESH', $null, 'User')
}

#@@TESTHOOK@@

try {
    foreach ($d in ((Get-MachinePath) -split ';')) {
        if (-not $d) { continue }
        $exe = Join-Path ([Environment]::ExpandEnvironmentVariables($d)) 'node.exe'
        if (Test-Path -LiteralPath $exe) {
            $v = [string](& $exe -v)
            if ($v -match '^v(\d+)' -and [int]$Matches[1] -lt $Needs) {
                Write-Host ("이미 설치된 오래된 Node.js($v)가 있어서 자동 설치로는 바뀌지 않아요.")
                Write-Host 'nodejs.org 에서 LTS 설치 파일을 받아 업데이트해 주세요.'
                exit 1
            }
            break
        }
    }

    Write-Host '최신 LTS 버전을 확인하는 중...'
    $idx = Get-Json 'https://nodejs.org/dist/index.json'
    $lts = @($idx | Where-Object { $_.lts }) | Select-Object -First 1
    if (-not $lts) { throw '버전 목록을 받지 못했어요.' }
    $ver = [string]$lts.version
    if ($ver -notmatch '^v\d+\.\d+\.\d+$') { throw '버전 목록 형식이 이상해요.' }

    $arch = 'x64'
    if (-not [Environment]::Is64BitOperatingSystem) { $arch = 'x86' }
    elseif ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { $arch = 'arm64' }
    $name = "node-$ver-win-$arch"
    $base = "https://nodejs.org/dist/$ver"
    $dest = Join-Path $env:LOCALAPPDATA 'Programs\node-portable'
    $nodeDir = Join-Path $dest $name

    $npmCli = Join-Path $nodeDir 'node_modules\npm\bin\npm-cli.js'
    if (-not ((Test-Path -LiteralPath (Join-Path $nodeDir 'node.exe')) -and (Test-Path -LiteralPath $npmCli))) {
        $stage = Join-Path $dest ('.unpack-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
        $zip = Join-Path $env:TEMP ($name + '-' + [Guid]::NewGuid().ToString('N') + '.zip')
        try {
            Write-Host "Node.js $ver 내려받는 중... (약 30MB, 1~3분)"
            Save-File "$base/$name.zip" $zip

            Write-Host '받은 파일이 온전한지 확인하는 중...'
            $sums = Get-Text "$base/SHASUMS256.txt"
            $m = [regex]::Match($sums, '(?m)^([0-9a-fA-F]{64})\s+' + [regex]::Escape("$name.zip") + '\s*$')
            if (-not $m.Success) { throw '확인용 값을 찾지 못했어요. 설치를 중단합니다.' }
            $real = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
            if ($real -ne $m.Groups[1].Value) { throw '받은 파일이 손상됐거나 바뀌었어요. 설치를 중단합니다.' }

            Write-Host '압축을 푸는 중...'
            [void](New-Item -ItemType Directory -Path $dest -Force)
            Expand-Archive -LiteralPath $zip -DestinationPath $stage -Force
            # an earlier, interrupted unpack of this same version is replaced
            if (Test-Path -LiteralPath $nodeDir) { Remove-Item -LiteralPath $nodeDir -Recurse -Force }
            Move-Item -LiteralPath (Join-Path $stage $name) -Destination $nodeDir
        } finally {
            if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue }
            if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force -ErrorAction SilentlyContinue }
        }
    }
    if (-not (Test-Path -LiteralPath (Join-Path $nodeDir 'node.exe'))) { throw '압축은 풀렸는데 node.exe 를 못 찾았어요.' }

    Set-UserPathFirst $nodeDir $dest
    Write-Host "Node.js $ver 설치 완료 (관리자 창 없이)."
    exit 0
} catch {
    Write-Host ('설치 중 문제가 생겼어요: ' + $_.Exception.Message)
    exit 1
}
