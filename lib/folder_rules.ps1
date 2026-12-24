# =====================================================================
#  "올려도 되는 폴더인가" 규칙. 대시보드 서버와 검은 창 메뉴가 함께 씁니다.
#  인코딩: UTF-8 (BOM), 줄바꿈: CRLF
# =====================================================================

function Test-Inside([string]$child, [string]$parent) {
    return ($child + '\').StartsWith($parent.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)
}

# 결과: @{ err = '' ; path = 전체경로 }  또는  @{ err = 코드 }
function Resolve-Folder([string]$raw, [string]$kitRoot) {
    $p = ([string]$raw).Trim().Trim('"').Trim()
    if (-not $p) { return @{ err = 'folder_required' } }
    if ($p -notmatch '^[A-Za-z]:\\' -or $p -match '[*?<>|"]') { return @{ err = 'folder_bad' } }
    try { $p = [IO.Path]::GetFullPath($p) } catch { return @{ err = 'folder_bad' } }
    if ([IO.File]::Exists($p)) { return @{ err = 'folder_isfile' } }
    if (-not [IO.Directory]::Exists($p)) { return @{ err = 'folder_missing' } }
    if ($p.TrimEnd('\').Length -le 2) { return @{ err = 'folder_root' } }
    $p = $p.TrimEnd('\')
    # 키트 자신(또는 키트를 품은 폴더)을 올리면 키트 파일이 공개됩니다.
    if ((Test-Inside $p $kitRoot) -or (Test-Inside $kitRoot $p)) { return @{ err = 'folder_kit' } }
    $wide = @($env:USERPROFILE, [Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('MyDocuments'),
        ($env:USERPROFILE + '\Downloads'), [Environment]::GetFolderPath('MyPictures'), [Environment]::GetFolderPath('MyVideos'),
        [Environment]::GetFolderPath('MyMusic'), ($env:USERPROFILE + '\Pictures'), ($env:USERPROFILE + '\Videos'),
        ($env:USERPROFILE + '\Music'), $env:APPDATA, $env:LOCALAPPDATA, $env:OneDrive)
    foreach ($w in $wide) { if ($w -and (Test-Inside $w $p)) { return @{ err = 'folder_wide' } } }
    foreach ($s in @($env:SystemRoot, $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramData)) {
        if ($s -and ((Test-Inside $p $s) -or (Test-Inside $s $p))) { return @{ err = 'folder_system' } }
    }
    # 로그인 정보·키가 들어 있는 곳: AppData 전체, 사용자 폴더 바로 아래의 점(.) 폴더
    if ($env:LOCALAPPDATA) {
        $appData = Split-Path -Parent $env:LOCALAPPDATA
        if ((Split-Path -Leaf $appData) -eq 'AppData' -and (Test-Inside $p $appData)) { return @{ err = 'folder_private' } }
    }
    if ($env:USERPROFILE -and ($p + '\').StartsWith($env:USERPROFILE.TrimEnd('\') + '\.', [StringComparison]::OrdinalIgnoreCase)) {
        return @{ err = 'folder_private' }
    }
    # 위쪽 폴더에 .vercel\repo.json 이 있으면 Vercel 은 그 위쪽 폴더를 통째로 올립니다.
    $up = Split-Path -Parent $p
    while ($up) {
        if ([IO.File]::Exists((Join-Path $up '.vercel\repo.json'))) { return @{ err = 'folder_repo' } }
        $up = Split-Path -Parent $up
    }
    return @{ err = ''; path = $p }
}

# ---------------------------------------------------------------------
# 이 키트로 한 번이라도 올린 폴더(프로젝트 번호 포함) 기록
function Get-PublishFile { return (Join-Path $env:LOCALAPPDATA 'Vercel-OneClick-Kit\published.txt') }

function Get-PublishKey([string]$folder) {
    $id = ''
    try {
        if ([IO.File]::Exists("$folder\.vercel\project.json")) {
            $id = [string](ConvertFrom-Json -InputObject ([IO.File]::ReadAllText("$folder\.vercel\project.json"))).projectId
        }
    } catch {}
    return ($folder.ToLowerInvariant() + '|' + $id)
}

function Test-Published([string]$folder) {
    try {
        $f = Get-PublishFile
        if ([IO.File]::Exists($f)) { return (@([IO.File]::ReadAllLines($f, [Text.Encoding]::UTF8)) -ccontains (Get-PublishKey $folder)) }
    } catch {}
    return $false
}

function Add-Published([string]$folder) {
    try {
        if (Test-Published $folder) { return }
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent (Get-PublishFile)))
        [IO.File]::AppendAllText((Get-PublishFile), (Get-PublishKey $folder) + "`r`n", [Text.Encoding]::UTF8)
    } catch {}
}
