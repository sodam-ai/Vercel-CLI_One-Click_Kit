# =====================================================================
#  검은 창 메뉴에서 "폴더를 고르고 / vercel 실행" 하는 부분.
#  RUN.bat 은 -File 로 부르고, start.ps1 은 dot-source 해서 씁니다.
#  인코딩: UTF-8 (BOM), 줄바꿈: CRLF
# =====================================================================
param([string]$What = '')

$ClassicRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
. (Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'folder_rules.ps1')

$FolderMessages = @{
    folder_bad     = '폴더 주소 형식이 아니에요. 예: C:\Users\이름\Documents\my-site'
    folder_isfile  = '파일이 아니라 폴더를 넣어 주세요.'
    folder_missing = '그런 폴더가 없어요.'
    folder_root    = '드라이브 전체는 올릴 수 없어요.'
    folder_kit     = '이 키트가 들어 있는 폴더는 올릴 수 없어요. 내 웹사이트 폴더를 골라 주세요.'
    folder_wide    = '바탕화면·문서·다운로드 같은 폴더는 통째로 공개될 수 있어 막았어요. 그 안의 웹사이트 폴더를 골라 주세요.'
    folder_system  = '윈도우/프로그램 폴더는 올릴 수 없어요.'
    folder_private = '로그인 정보나 비밀 파일이 들어 있는 곳이라 올릴 수 없어요.'
    folder_link    = '네트워크 폴더(NAS·공유 폴더)이거나 실제 위치를 확인할 수 없는 폴더는 올릴 수 없어요. 내 PC 안의 폴더로 복사한 뒤 골라 주세요.'
    folder_repo    = '위쪽 폴더가 Vercel 저장소로 연결돼 있어 통째로 올라가요. 다른 폴더를 골라 주세요.'
}

function Read-Answer([string]$prompt) {
    $a = Read-Host $prompt
    if ($null -eq $a) { return '' }
    return $a.Trim()
}

function Get-LastFolderFile { return (Join-Path $env:LOCALAPPDATA 'Vercel-OneClick-Kit\folder.txt') }

# 올바른 폴더 경로를 돌려주거나, 취소하면 '' 을 돌려줍니다.
function Select-ProjectFolder {
    $last = ''
    try {
        $f = Get-LastFolderFile
        if ([IO.File]::Exists($f)) {
            $r = Resolve-Folder ([IO.File]::ReadAllText($f, [Text.Encoding]::UTF8)) $ClassicRoot
            if (-not $r.err) { $last = $r.path }
        }
    } catch {}
    Write-Host ''
    Write-Host '  내 프로젝트(웹사이트) 폴더를 끌어다 놓거나 경로를 붙여넣고 Enter.' -ForegroundColor Cyan
    if ($last) { Write-Host ('  (그냥 Enter = 지난번 폴더: {0})' -f $last) -ForegroundColor DarkGray }
    else       { Write-Host '  (그냥 Enter = 취소)' -ForegroundColor DarkGray }
    $typed = Read-Answer '  폴더'
    if (-not $typed) { $typed = $last }
    if (-not $typed) { Write-Host '  취소했습니다.' -ForegroundColor Gray; return '' }
    $r = Resolve-Folder $typed $ClassicRoot
    if ($r.err) { Write-Host ('  ' + $FolderMessages[$r.err]) -ForegroundColor Yellow; return '' }
    try {
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent (Get-LastFolderFile)))
        [IO.File]::WriteAllText((Get-LastFolderFile), $r.path, [Text.Encoding]::UTF8)
    } catch {}
    Write-Host ('  선택한 폴더: {0}' -f $r.path) -ForegroundColor White
    return $r.path
}

function Read-DeployUrl {
    $u = (Read-Answer '  배포 주소(URL)를 붙여넣고 Enter (그냥 Enter=취소)')
    $u = ($u -replace '^https://', '').TrimEnd('/')
    if (-not $u) { return '' }
    if ($u -notmatch '^[A-Za-z0-9_][A-Za-z0-9._-]*(/[A-Za-z0-9._~/-]*)?$') {
        Write-Host '  주소 형식이 아니에요. 예: my-site-abc123.vercel.app' -ForegroundColor Yellow
        return ''
    }
    return $u
}

function Invoke-InFolder([string]$folder, [string[]]$vercelArgs) {
    Push-Location -LiteralPath $folder -ErrorAction Stop
    try { & vercel @vercelArgs } finally { Pop-Location }
}

# vercel 을 파이프 없이 실행해야 질문(대화형)이 동작하므로 값을 return 하지 않고
# 실행 여부를 $global:ClassicRan 에 남깁니다.
function Invoke-Classic([string]$action) {
    $global:ClassicRan = $false
    if ($action -match '^(promote|rollback|redeploy)$') {
        $u = Read-DeployUrl
        if (-not $u) { return }
        $global:ClassicRan = $true
        & vercel $action $u
        return
    }

    if ($action -eq 'alias') {
        $u = Read-DeployUrl
        if (-not $u) { return }
        $d = Read-Answer '  붙일 주소(도메인) (그냥 Enter=취소)'
        if ($d -notmatch '^([A-Za-z0-9-]+\.)+[A-Za-z][A-Za-z0-9-]+$') { Write-Host '  취소했습니다.' -ForegroundColor Gray; return }
        $global:ClassicRan = $true
        & vercel alias set $u $d
        return
    }

    $folder = Select-ProjectFolder
    if (-not $folder) { return }
    $linked = [IO.File]::Exists("$folder\.vercel\project.json") -or [IO.File]::Exists("$folder\.vercel\repo.json")
    $vercelArgs = $null
    switch ($action) {
        'deploy-preview' {
            if (-not $linked -or -not (Test-Published $folder)) {
                Write-Host '  [알림] 처음 올리는 프로젝트는 "미리보기"여도 누구나 볼 수 있는 진짜 주소가 만들어져요.' -ForegroundColor Yellow
            }
            $vercelArgs = @()
        }
        'deploy-prod' {
            Write-Host '  [알림] 방문자가 바로 보는 진짜 사이트로 올립니다.' -ForegroundColor Yellow
            $vercelArgs = @('--prod')
        }
        'domains-add' {
            $d = Read-Answer '  추가할 도메인 이름 (그냥 Enter=취소)'
            if ($d -notmatch '^([A-Za-z0-9-]+\.)+[A-Za-z][A-Za-z0-9-]+$') { Write-Host '  취소했습니다.' -ForegroundColor Gray; return }
            $vercelArgs = @('domains', 'add', $d)
            # 프로젝트 이름을 함께 줘야 내 사이트에 연결됩니다. 이름이 없으면 계정에만 등록됩니다.
            $project = ''
            try {
                $info = ConvertFrom-Json -InputObject ([IO.File]::ReadAllText("$folder\.vercel\project.json"))
                $project = [string]$info.projectName
                if (-not $project) { $project = [string]$info.projectId }
            } catch {}
            if ($project -match '^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$') { $vercelArgs += $project }
            else { Write-Host '  [알림] 이 폴더는 연결된 프로젝트가 없어, 도메인이 계정에만 등록되고 사이트에는 붙지 않아요.' -ForegroundColor Yellow }
        }
        'logs' {
            # "vercel logs" 는 연결된 프로젝트 폴더에서만 됩니다.
            if (-not $linked) { Write-Host '  이 폴더는 아직 Vercel 프로젝트에 연결되지 않았어요. 한 번 올리거나 연결한 뒤 다시 해 주세요.' -ForegroundColor Yellow; return }
            $u = Read-DeployUrl
            if (-not $u) { return }
            $vercelArgs = @('logs', '--deployment', $u)
        }
        'env-ls'   { $vercelArgs = @('env', 'ls') }
        'env-add'  { $vercelArgs = @('env', 'add') }
        'env-rm'   { $vercelArgs = @('env', 'rm') }
        'env-pull' { $vercelArgs = @('env', 'pull') }
        { $_ -in 'link', 'pull', 'dev', 'init', 'open' } { $vercelArgs = @($action) }
        default { Write-Host "  알 수 없는 작업: $action" -ForegroundColor Yellow; return }
    }
    if ($action -like 'deploy-*') {
        $secrets = @(Get-SecretFiles $folder)
        if ($secrets.Count) {
            $named = @($secrets | Where-Object { $_ -ne '*' -and $_ -ne '+' })
            $rest = ''
            if ($secrets -contains '+') { $rest = ' 외 더 있어요' }
            if ($named.Count) { Write-Host ('  [주의] 비밀 파일이 함께 올라갑니다: ' + ($named -join ', ') + $rest) -ForegroundColor Yellow }
            if ($secrets -contains '*') { Write-Host '  [주의] 파일이 너무 많거나 읽을 수 없는 곳이 있어, 비밀 파일을 끝까지 확인하지 못했어요.' -ForegroundColor Yellow }
            if ((Read-Answer '  그래도 올릴까요? (y=올리기, 그냥 Enter=취소)') -ne 'y') { Write-Host '  취소했습니다.' -ForegroundColor Gray; return }
        }
    }
    Write-Host ''
    $global:ClassicRan = $true
    Invoke-InFolder $folder $vercelArgs
    if ($LASTEXITCODE -eq 0 -and $action -like 'deploy-*') { Add-Published $folder }
}

if ($What) {
    try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
    Invoke-Classic $What
}
