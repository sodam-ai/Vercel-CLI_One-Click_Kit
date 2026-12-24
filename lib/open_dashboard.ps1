# =====================================================================
#  대시보드 창 열기. bat 파일이 이 스크립트를 부릅니다.
#  성공하면 종료코드 0 (bat 창은 닫힘), 실패하면 1 (bat 이 검은 창 메뉴로 이어감)
#  인코딩: UTF-8 (BOM), 줄바꿈: CRLF
# =====================================================================
param([string]$Tab = 'home')

$ErrorActionPreference = 'Stop'
try {
    $lib  = Split-Path -Parent $MyInvocation.MyCommand.Path
    $root = Split-Path -Parent $lib

    # 다운로드 차단(Mark of the Web) 해제
    try { @(Get-ChildItem -LiteralPath $root -Filter '*.bat' -File) + @(Get-ChildItem -LiteralPath (Join-Path $root 'lib') -File) | Unblock-File -ErrorAction SilentlyContinue } catch {}

    Write-Host ''
    Write-Host '  대시보드 창을 여는 중입니다. 잠시만 기다려 주세요...' -ForegroundColor Gray

    $dir = Join-Path $env:TEMP ('vercel-kit-' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($dir)
    $env:VKIT_DIR  = $dir
    $env:VKIT_ROOT = $root
    $env:VKIT_TAB  = $Tab

    $server = Join-Path $lib 'dash_server.ps1'
    $p = Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -WindowStyle Hidden -PassThru -WorkingDirectory $env:TEMP `
        -ArgumentList ('-NoProfile -ExecutionPolicy Bypass -File "' + $server + '"')

    for ($i = 0; $i -lt 100; $i++) {
        if ([IO.File]::Exists((Join-Path $dir 'ready'))) { exit 0 }
        if ([IO.File]::Exists((Join-Path $dir 'fail')) -or $p.HasExited) { break }
        Start-Sleep -Milliseconds 300
    }
    # 늦게 뜨는 창이 검은 창 메뉴와 겹치지 않도록 서버에 중단을 알림
    try { [IO.File]::WriteAllText((Join-Path $dir 'abort'), '1') } catch {}
} catch {}

Write-Host '  대시보드 창을 열 수 없어 검은 창 메뉴로 이어서 진행합니다.' -ForegroundColor Yellow
Write-Host ''
exit 1
