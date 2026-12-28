# =====================================================================
#  "올려도 되는 폴더인가" 규칙. 대시보드 서버와 검은 창 메뉴가 함께 씁니다.
#  인코딩: UTF-8 (BOM), 줄바꿈: CRLF
# =====================================================================

function Test-Inside([string]$child, [string]$parent) {
    return ($child + '\').StartsWith($parent.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)
}

# 지름길 폴더(정션·링크)나 가상 드라이브(subst) 뒤의 실제 위치를 윈도우에 물어봅니다.
# 네트워크 위치는 \\서버\공유\... 모양으로 돌려줍니다.
# 알 수 없으면 받은 주소를 그대로 돌려주고, -Strict 를 주면 $null 을 돌려줍니다.
function Get-RealPath([string]$path, [switch]$Strict) {
    try {
        if (-not ('VKit.Disk' -as [type])) {
            Add-Type -Namespace VKit -Name Disk -MemberDefinition @'
[DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
public static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateFileW(string name, uint access, uint share, IntPtr security, uint mode, uint flags, IntPtr template);
[DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
public static extern uint GetFinalPathNameByHandleW(Microsoft.Win32.SafeHandles.SafeFileHandle handle, System.Text.StringBuilder path, uint size, uint flags);
'@
        }
        # 내용은 읽지 않고(access 0) 폴더를 열기만 합니다.
        $handle = [VKit.Disk]::CreateFileW($path, 0, 7, [IntPtr]::Zero, 3, 0x02000000, [IntPtr]::Zero)
        try {
            if (-not $handle.IsInvalid) {
                $sb = New-Object Text.StringBuilder 32768
                $n = [VKit.Disk]::GetFinalPathNameByHandleW($handle, $sb, 32768, 0)
                if ($n -gt 0 -and $n -lt 32768) {
                    $real = $sb.ToString()
                    if ($real -match '^\\\\\?\\([A-Za-z]:\\.*)$') { return $Matches[1] }
                    if ($real -match '^\\\\\?\\UNC\\(.+)$') { return '\\' + $Matches[1] }
                }
            }
        } finally { $handle.Dispose() }
    } catch {}
    if ($Strict) { return $null }
    return $path
}

# 지름길(정션·링크)을 거치는 주소인지. 알 수 없으면 거친다고 봅니다.
function Test-HasLink([string]$path) {
    $q = $path
    while ($q -and $q.Length -gt 3) {
        try { if ([IO.File]::GetAttributes($q) -band [IO.FileAttributes]::ReparsePoint) { return $true } } catch { return $true }
        $q = Split-Path -Parent $q
    }
    return $false
}

# 네트워크 드라이브인지, subst 로 만든 가상 드라이브인지. 알 수 없으면 그렇다고 봅니다.
function Test-NetworkDrive([string]$path) {
    try { return ((New-Object IO.DriveInfo ($path.Substring(0, 3))).DriveType -eq [IO.DriveType]::Network) } catch { return $true }
}

function Test-SubstDrive([string]$path) {
    try {
        $drive = $path.Substring(0, 2)
        return [bool]@(& "$env:SystemRoot\System32\subst.exe" | Where-Object { $_.StartsWith($drive, [StringComparison]::OrdinalIgnoreCase) }).Count
    } catch { return $true }
}

# 다운로드 폴더는 「속성 → 위치」로 옮길 수 있어서 윈도우 설정에서 읽습니다.
function Get-DownloadsFolder {
    try {
        return [string](Get-ItemProperty -LiteralPath 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders' -ErrorAction Stop).'{374DE290-123F-4565-9164-39C4925E467B}'
    } catch { return '' }
}

# 올리면 안 되는 이유 코드. 괜찮으면 빈 문자열.
function Get-BlockReason([string]$p, $kitRoots) {
    $p = $p.TrimEnd('\')
    if ($p.Length -le 2) { return 'folder_root' }
    # 키트 자신(또는 키트를 품은 폴더)을 올리면 키트 파일이 공개됩니다.
    foreach ($k in $kitRoots) { if ((Test-Inside $p $k) -or (Test-Inside $k $p)) { return 'folder_kit' } }
    $wide = @($env:USERPROFILE, [Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('MyDocuments'),
        ($env:USERPROFILE + '\Downloads'), [Environment]::GetFolderPath('MyPictures'), [Environment]::GetFolderPath('MyVideos'),
        [Environment]::GetFolderPath('MyMusic'), ($env:USERPROFILE + '\Pictures'), ($env:USERPROFILE + '\Videos'),
        ($env:USERPROFILE + '\Music'), $env:APPDATA, $env:LOCALAPPDATA, $env:OneDrive, (Get-DownloadsFolder))
    # 지켜야 할 폴더 자체가 지름길(정션)일 수 있어서, 보이는 주소와 실제 위치를 둘 다 비교합니다.
    foreach ($w in $wide) {
        if ($w -and ((Test-Inside $w $p) -or (Test-Inside (Get-RealPath $w) $p))) { return 'folder_wide' }
    }
    foreach ($s in @($env:SystemRoot, $env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramData)) {
        if ($s -and ((Test-Inside $p $s) -or (Test-Inside $s $p))) { return 'folder_system' }
    }
    # 로그인 정보·키가 들어 있는 곳: AppData 전체, 사용자 폴더 바로 아래의 점(.) 폴더
    if ($env:LOCALAPPDATA) {
        foreach ($local in @($env:LOCALAPPDATA, (Get-RealPath $env:LOCALAPPDATA))) {
            $appData = Split-Path -Parent $local
            if ((Split-Path -Leaf $appData) -eq 'AppData' -and (Test-Inside $p $appData)) { return 'folder_private' }
        }
    }
    if ($env:USERPROFILE) {
        foreach ($me in @($env:USERPROFILE, (Get-RealPath $env:USERPROFILE))) {
            if (($p + '\').StartsWith($me.TrimEnd('\') + '\.', [StringComparison]::OrdinalIgnoreCase)) { return 'folder_private' }
        }
    }
    # 위쪽 폴더에 .vercel\repo.json 이 있으면 Vercel 은 그 위쪽 폴더를 통째로 올립니다.
    $up = Split-Path -Parent $p
    while ($up) {
        if ([IO.File]::Exists((Join-Path $up '.vercel\repo.json'))) { return 'folder_repo' }
        $up = Split-Path -Parent $up
    }
    return ''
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
    # 보이는 주소와 실제 위치를 둘 다 검사합니다(지름길 폴더·가상 드라이브로 규칙을 건너뛰지 못하게).
    $kitRoots = @($kitRoot, (Get-RealPath $kitRoot))
    foreach ($q in @($p, (Get-RealPath $p))) {
        $why = Get-BlockReason $q $kitRoots
        if ($why) { return @{ err = $why } }
    }
    # 네트워크 폴더는 어느 PC의 어떤 폴더인지(내 PC의 문서 폴더일 수도) 확인할 수 없어 모두 막습니다.
    $real = Get-RealPath $p -Strict
    if ((Test-NetworkDrive $p) -or ($real -and $real.StartsWith('\\'))) { return @{ err = 'folder_link' } }
    # 실제 위치를 모르는 지름길 폴더·가상 드라이브도 검사할 수 없습니다.
    if (-not $real -and ((Test-HasLink $p) -or (Test-SubstDrive $p))) { return @{ err = 'folder_link' } }
    return @{ err = ''; path = $p }
}

# .vercelignore 의 규칙을 정규식으로 바꿉니다. '!'(다시 포함)가 하나라도 있으면
# 잘못 숨기지 않도록 아무것도 제외하지 않습니다.
function Get-IgnorePatterns([string]$folder) {
    $out = @()
    if (-not [IO.File]::Exists("$folder\.vercelignore")) { return $out }
    # Vercel 과 똑같이 읽습니다: 바이트를 그대로 UTF-8 로(BOM 을 지워 주지 않음), 앞 공백은 규칙의 일부.
    # 키트가 더 너그럽게 읽으면, 실제로는 올라가는 비밀 파일을 "빠진다"고 믿게 됩니다.
    try { $text = [Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes("$folder\.vercelignore")) } catch { return $out }
    foreach ($line in ($text -split '\r?\n')) {
        $raw = $line -replace '^\./', ''
        $t = $raw.TrimEnd([char[]]@(' ', "`t"))
        if (-not $t -or $t -match '^#') { continue }
        if ($t -match '^!') { return @() }
        # Vercel 과 똑같이 해석한다고 확인된 모양만 믿습니다. 대괄호, 역빗금, 겹친 빗금, 그리고
        # 폴더 한 칸을 통째로 쓰지 않는 '**'(예: **.pem)나 두 번 쓰는 '**' 는 '안 빠진다'고 보고 경고합니다.
        if ($t -match '[\[\]\\]|//|[^/]\*\*|\*\*[^/]|\*\*.*\*\*') { continue }
        $tail = '(/|$)'
        if ($t.EndsWith('/')) { $tail = '/' }   # "이름/" 은 폴더만 뺍니다
        $t = $t.TrimEnd('/')
        $rooted = $raw -match '/(?!\z)'   # Vercel 은 뒤 공백을 지우기 전 줄로 '맨 위 전용'을 정합니다
        $t = $t.TrimStart('/')
        if (-not $t) { continue }
        $rx = [Regex]::Escape($t).Replace('\*\*', '.*').Replace('\*', '[^/]*').Replace('\?', '[^/]')
        if ($rooted) { $out += '^' + $rx + $tail } else { $out += '(^|/)' + $rx + $tail }
    }
    return $out
}

# Vercel 은 내 규칙을 자기 기본 제외 목록 '뒤에' 붙입니다. 그래서 '!'(다시 포함) 줄이 있으면
# 원래 빠지던 .env.local 도 다시 올라갈 수 있습니다.
function Test-IgnoreReinclude([string]$folder) {
    foreach ($name in '.vercelignore', '.nowignore') {
        $f = "$folder\$name"
        if (-not [IO.File]::Exists($f)) { continue }
        try { $text = [Text.Encoding]::UTF8.GetString([IO.File]::ReadAllBytes($f)) } catch { return $true }
        if ($text -match '(^|\n)(\./)?!') { return $true }
    }
    return $false
}

function Test-SecretName([string]$path, [string]$name, [bool]$reincluded) {
    if ($name -match '^\.env(\..+)?\.(example|sample|template)$') { return $false }
    if (-not $reincluded -and $name -match '^\.env(\..+)?\.local$') { return $false }
    if ($name -match '^(\.env(\..+)?|\.envrc|.+\.(pem|key|pfx|p12)|id_(rsa|dsa|ecdsa|ed25519)|(credentials|secrets)\.json|.*service[-_]?account.*\.json|.*firebase-adminsdk.*\.json)$') { return $true }
    # .npmrc 는 로그인 열쇠가 적혀 있을 때만 비밀 파일입니다.
    if ($name -eq '.npmrc') {
        try { return ([IO.File]::ReadAllText($path) -match '_authToken|_auth\s*=|_password') } catch { return $false }
    }
    return $false
}

# Vercel 이 알아서 빼는 것은 .env.local 계열뿐이고, 다른 비밀 파일은 그대로 올라갑니다.
# 비밀 파일로 보이는 것을 최대 5개 돌려줍니다. 하위 폴더까지 살펴보며,
# Vercel 이 원래 올리지 않는 폴더와 .vercelignore 에 적은 것은 제외합니다.
# 끝까지 살펴보지 못했으면 목록 끝에 '*' (파일 이름에 쓸 수 없는 글자)를 붙입니다.
$SecretScanLimit = 20000
function Get-SecretFiles([string]$folder) {
    $found = @()
    $partial = $false
    try {
        $root = $folder.TrimEnd('\')
        $skip = @(Get-IgnorePatterns $root)
        $reincluded = Test-IgnoreReinclude $root
        $queue = New-Object Collections.Queue
        $queue.Enqueue($root)
        $seen = 0
        while ($queue.Count -and $found.Count -lt 6) {
            if ($seen -ge $SecretScanLimit) { $partial = $true; break }
            $dir = [string]$queue.Dequeue()
            try {
                foreach ($f in [IO.Directory]::EnumerateFiles($dir)) {
                    if ($found.Count -ge 6) { break }
                    $seen++
                    if ($seen -gt $SecretScanLimit) { $partial = $true; break }
                    if (-not (Test-SecretName $f ([IO.Path]::GetFileName($f)) $reincluded)) { continue }
                    $rel = $f.Substring($root.Length + 1).Replace('\', '/')
                    if (-not @($skip | Where-Object { $rel -match $_ }).Count) { $found += $rel }
                }
                foreach ($d in [IO.Directory]::EnumerateDirectories($dir)) {
                    if (@('node_modules', '.git', '.vercel', '.next', '.venv', 'venv', '__pycache__') -contains [IO.Path]::GetFileName($d)) { continue }
                    $seen++   # 폴더도 세어야 자기를 가리키는 지름길에서 끝이 납니다
                    if ($seen -gt $SecretScanLimit) { $partial = $true; break }
                    $queue.Enqueue($d)
                }
            } catch { $partial = $true }
        }
    } catch { $partial = $true }
    # 화면에는 5개까지만 적고, 더 있으면 '+' 로 알립니다 (말없이 빠지면 "그게 전부"로 읽힙니다)
    if ($found.Count -gt 5) { $found = @($found[0..4]) + '+' }
    if ($partial) { $found += '*' }
    return $found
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
