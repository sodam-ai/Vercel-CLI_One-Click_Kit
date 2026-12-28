# =====================================================================
#  Vercel One-Click Kit - local dashboard server (ASCII only).
#  Started by lib\open_dashboard.ps1. Listens on 127.0.0.1 only.
#  Env in: VKIT_DIR (work folder), VKIT_ROOT (kit folder), VKIT_TAB (first screen)
# =====================================================================
$ErrorActionPreference = 'Stop'
try { [Console]::InputEncoding = New-Object Text.UTF8Encoding($false) } catch {}

$dir = $env:VKIT_DIR
$lib = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = $env:VKIT_ROOT
if (-not $root) { $root = Split-Path -Parent $lib }
$root = [IO.Path]::GetFullPath($root).TrimEnd('\')
$neutral = Join-Path $dir 'work'
$stateDir = Join-Path $env:LOCALAPPDATA 'Vercel-OneClick-Kit'
$NodeNeeds = 22

$script:job = $null
$script:log = New-Object Text.StringBuilder
$script:logBase = 0
$script:lastPing = Get-Date
$script:byeAt = $null
$script:browser = $null
$script:quit = $false
$script:listener = $null
$script:verCache = @{}

function Write-Mark([string]$name, [string]$text) {
  try { [IO.File]::WriteAllText((Join-Path $dir $name), $text) } catch {}
}

function Get-FreshPath {
  $m = [Environment]::ExpandEnvironmentVariables([string][Environment]::GetEnvironmentVariable('Path', 'Machine'))
  $u = [Environment]::ExpandEnvironmentVariables([string][Environment]::GetEnvironmentVariable('Path', 'User'))
  $all = New-Object System.Collections.ArrayList
  foreach ($part in (($m + ';' + $u + ';' + $env:Path) -split ';')) {
    if ($part -and (-not $all.Contains($part))) { [void]$all.Add($part) }
  }
  return ($all -join ';')
}

function Find-Browser {
  $c = @(
    ($env:ProgramFiles + '\Microsoft\Edge\Application\msedge.exe'),
    (${env:ProgramFiles(x86)} + '\Microsoft\Edge\Application\msedge.exe'),
    ($env:LOCALAPPDATA + '\Microsoft\Edge\Application\msedge.exe'),
    ($env:ProgramFiles + '\Google\Chrome\Application\chrome.exe'),
    (${env:ProgramFiles(x86)} + '\Google\Chrome\Application\chrome.exe'),
    ($env:LOCALAPPDATA + '\Google\Chrome\Application\chrome.exe')
  )
  foreach ($p in $c) { if ($p -and (Test-Path -LiteralPath $p)) { return $p } }
  return $null
}

function Open-Browser($exe, $args_) { return (Start-Process -FilePath $exe -ArgumentList $args_ -PassThru) }

function Open-Target($file, $argStr, $cwd) {
  $psi = New-Object Diagnostics.ProcessStartInfo
  $psi.FileName = $file
  if ($argStr) { $psi.Arguments = $argStr }
  if ($cwd) { $psi.WorkingDirectory = $cwd }
  $psi.UseShellExecute = $true
  [void][Diagnostics.Process]::Start($psi)
}

#@@TESTHOOK@@

. (Join-Path $lib 'folder_rules.ps1')

# ---------------------------------------------------------------- tools
function Find-OnPath([string]$name) {
  foreach ($d in ($env:Path -split ';')) {
    if (-not $d) { continue }
    try { $p = [IO.Path]::Combine($d.Trim('"'), $name) } catch { continue }
    if ([IO.File]::Exists($p)) { return $p }
  }
  return $null
}

# find the javascript entry behind an npm-style .cmd shim, so it can run without cmd.exe
function Find-JsEntry([string]$shim, [string]$usual) {
  if (-not $shim) { return $null }
  $base = Split-Path -Parent $shim
  $p = Join-Path $base $usual
  if ([IO.File]::Exists($p)) { return $p }
  $m = [regex]::Match([IO.File]::ReadAllText($shim), '"%~?dp0%?\\?([^"%]+\.js)"')
  if ($m.Success) {
    $p = [IO.Path]::GetFullPath((Join-Path $base $m.Groups[1].Value))
    if ([IO.File]::Exists($p)) { return $p }
  }
  return $null
}

function Get-Tools {
  $env:Path = Get-FreshPath
  $node = Find-OnPath 'node.exe'
  $vc = $null
  $npm = $null
  if ($node) {
    $vc = Find-JsEntry (Find-OnPath 'vercel.cmd') 'node_modules\vercel\dist\vc.js'
    $npm = Find-JsEntry (Find-OnPath 'npm.cmd') 'node_modules\npm\bin\npm-cli.js'
    if (-not $npm) {
      $p = Join-Path (Split-Path -Parent $node) 'node_modules\npm\bin\npm-cli.js'
      if ([IO.File]::Exists($p)) { $npm = $p }
    }
  }
  return @{ node = $node; vc = $vc; npm = $npm }
}

function ConvertTo-Arg([string]$a) {
  if ($a -match '^[A-Za-z0-9_./:=@+-]+\z') { return $a }
  $e = $a -replace '(\\*)"', '$1$1\"'
  $e = $e -replace '(\\+)\z', '$1$1'
  return '"' + $e + '"'
}

function New-StartInfo([string]$file, [string[]]$argList, [string]$cwd) {
  $psi = New-Object Diagnostics.ProcessStartInfo
  $psi.FileName = $file
  $psi.Arguments = (($argList | ForEach-Object { ConvertTo-Arg $_ }) -join ' ')
  $psi.WorkingDirectory = $cwd
  $psi.UseShellExecute = $false
  $psi.CreateNoWindow = $true
  $psi.RedirectStandardInput = $true
  $psi.RedirectStandardOutput = $true
  $psi.RedirectStandardError = $true
  $psi.EnvironmentVariables['NO_UPDATE_NOTIFIER'] = '1'
  $psi.EnvironmentVariables['NO_COLOR'] = '1'
  return $psi
}

function Get-QuickOutput([string]$file, [string[]]$argList) {
  try {
    $p = [Diagnostics.Process]::Start((New-StartInfo $file $argList $neutral))
    $p.StandardInput.BaseStream.Close()
    $o = $p.StandardOutput.ReadToEndAsync()
    $e = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit(20000)) { Stop-Tree $p; return '' }
    return $o.Result.Trim()
  } catch { return '' }
}

function Get-Version([string]$key, [scriptblock]$probe) {
  if (-not $script:verCache.ContainsKey($key)) {
    $v = [string](& $probe)
    if (-not $v) { return '' }
    $script:verCache[$key] = $v
  }
  return $script:verCache[$key]
}

function Get-AuthPaths {
  return @(
    ($env:APPDATA + '\com.vercel.cli\Data\auth.json'),
    ($env:LOCALAPPDATA + '\com.vercel.cli\Data\auth.json'),
    ($env:APPDATA + '\xdg.data\com.vercel.cli\auth.json'),
    ($env:APPDATA + '\com.vercel.cli\auth.json'),
    ($env:LOCALAPPDATA + '\com.vercel.cli\auth.json'),
    ($env:USERPROFILE + '\.vercel\auth.json')
  )
}

function Test-LoggedIn {
  foreach ($p in Get-AuthPaths) {
    if ([IO.File]::Exists($p)) {
      try { if ([IO.File]::ReadAllText($p) -match '"token"\s*:\s*"[^"]+"') { return $true } } catch {}
    }
  }
  return $false
}

# The team chosen at sign-in or with "switch". Vercel will not pick one by itself when
# it runs without a terminal, so it has to be passed along.
function Get-SavedTeam {
  $paths = @(Get-AuthPaths)
  # other folders can hold settings from an older install; use the ones beside the sign-in in use
  $live = @($paths | Where-Object { [IO.File]::Exists($_) })
  if ($live.Count) { $paths = @($live[0]) }
  foreach ($p in $paths) {
    $c = Join-Path (Split-Path -Parent $p) 'config.json'
    if ([IO.File]::Exists($c)) {
      try {
        $t = [string](ConvertFrom-Json -InputObject ([IO.File]::ReadAllText($c))).currentTeam
        if ($t -cmatch '^[A-Za-z0-9_-]{1,100}\z') { return $t }
      } catch {}
    }
  }
  return ''
}

# A new site gets a name made from its folder plus four letters taken from the full path,
# so it can never land on an existing project that merely has the same folder name.
function Get-SiteName([string]$folder) {
  $slug = ([IO.Path]::GetFileName($folder.TrimEnd('\')).ToLowerInvariant() -replace '[^a-z0-9]+', '-').Trim('-')
  if ($slug.Length -gt 40) { $slug = $slug.Substring(0, 40).TrimEnd('-') }
  if (-not $slug) { $slug = 'site' }
  $sha = [Security.Cryptography.SHA1]::Create()
  try { $h = $sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($folder.ToLowerInvariant())) } finally { $sha.Dispose() }
  $abc = 'abcdefghijkmnpqrstuvwxyz23456789'
  $tail = -join (0..3 | ForEach-Object { $abc[$h[$_] % $abc.Length] })
  return "$slug-$tail"
}

function Get-LinkInfo([string]$folder) {
  try {
    if ([IO.File]::Exists("$folder\.vercel\project.json")) {
      return ConvertFrom-Json -InputObject ([IO.File]::ReadAllText("$folder\.vercel\project.json"))
    }
  } catch {}
  return $null
}

function Get-VercelVersion($t) {
  if (-not $t.vc) { return '' }
  $vv = Get-Version $t.vc {
    $pj = Join-Path (Split-Path -Parent (Split-Path -Parent $t.vc)) 'package.json'
    if ([IO.File]::Exists($pj)) { (ConvertFrom-Json -InputObject ([IO.File]::ReadAllText($pj))).version }
    else { Get-QuickOutput $t.node @($t.vc, '--version') }
  }
  $m = [regex]::Match([string]$vv, '\d+\.\d+\.\d+')
  if ($m.Success) { return $m.Value }
  return [string]$vv
}

# Delete commands need --confirm-name, which appeared in 65.15 / 65.16.
$MinVercel = '65.16.0'
function Test-OldVercel($t) {
  $v = Get-VercelVersion $t
  if (-not $v) { return $false }
  try { return ([version]$v -lt [version]$MinVercel) } catch { return $false }
}

# ---------------------------------------------------------------- project folder (rules: folder_rules.ps1)
function Test-Linked([string]$folder) {
  return ([IO.File]::Exists($folder + '\.vercel\project.json') -or [IO.File]::Exists($folder + '\.vercel\repo.json'))
}

function Get-FolderInfo([string]$raw) {
  $r = Resolve-Folder $raw $root
  if ($r.err) { return @{ ok = $false; err = $r.err } }
  $p = $r.path
  $names = @()
  $more = $false
  try {
    foreach ($e in [IO.Directory]::EnumerateFileSystemEntries($p)) {
      if ($names.Count -ge 40) { $more = $true; break }
      $n = [IO.Path]::GetFileName($e)
      if ([IO.Directory]::Exists($e)) { $n += '/' }
      $names += $n
    }
  } catch {}
  $web = $false
  foreach ($m in @('index.html', 'vercel.json', 'package.json', 'next.config.js', 'next.config.mjs', 'next.config.ts', 'dist', 'public', 'build', 'out', 'api')) {
    if ([IO.File]::Exists("$p\$m") -or [IO.Directory]::Exists("$p\$m")) { $web = $true; break }
  }
  $project = [string](Get-LinkInfo $p).projectName
  $suggested = ''
  if (-not (Test-Linked $p)) { $suggested = Get-SiteName $p }
  return @{ ok = $true; path = $p; suggestedName = $suggested; linked = (Test-Linked $p); published = ((Test-Linked $p) -and (Test-Published $p)); project = $project; files = @($names); more = $more; looksWeb = $web; envFile = [IO.File]::Exists("$p\.env.local"); secrets = @(Get-SecretFiles $p) }
}

function Save-LastFolder([string]$p) {
  try {
    [void][IO.Directory]::CreateDirectory($stateDir)
    [IO.File]::WriteAllText((Join-Path $stateDir 'folder.txt'), $p, [Text.Encoding]::UTF8)
  } catch {}
}

function Get-LastFolder {
  try {
    $f = Join-Path $stateDir 'folder.txt'
    if ([IO.File]::Exists($f)) { return [IO.File]::ReadAllText($f, [Text.Encoding]::UTF8).Trim() }
  } catch {}
  return ''
}

# ---------------------------------------------------------------- jobs
function Test-Running { return ($script:job -ne $null -and -not $script:job.done) }

function Add-Log([string]$text) {
  [void]$script:log.Append($text)
  if ($script:log.Length -gt 400000) {
    $cut = $script:log.Length - 300000
    [void]$script:log.Remove(0, $cut)
    $script:logBase += $cut
  }
}

function New-Pipe($reader) {
  $p = @{ stream = $reader.BaseStream; buf = (New-Object byte[] 65536); dec = [Text.Encoding]::UTF8.GetDecoder(); task = $null; eof = $false }
  $p.task = $p.stream.ReadAsync($p.buf, 0, $p.buf.Length)
  return $p
}

function Read-Pipe($pipe) {
  # keep taking what arrives: the command cannot go on until its output is read.
  # The time limit lets the window be answered even when output never pauses.
  $taken = 0
  $watch = [Diagnostics.Stopwatch]::StartNew()
  while (-not $pipe.eof -and $taken -lt 1048576 -and $watch.ElapsedMilliseconds -lt 100 -and [Threading.Tasks.Task]::WaitAny(@($pipe.task), 10) -ge 0) {
    $n = 0
    if (-not $pipe.task.IsFaulted -and -not $pipe.task.IsCanceled) { $n = $pipe.task.Result }
    if ($n -le 0) { $pipe.eof = $true; return }
    $chars = New-Object char[] ($n + 4)
    $c = $pipe.dec.GetChars($pipe.buf, 0, $n, $chars, 0)
    Add-Log (New-Object string ($chars, 0, $c))
    $taken += $n
    $pipe.task = $pipe.stream.ReadAsync($pipe.buf, 0, $pipe.buf.Length)
  }
}

function Start-Step {
  $j = $script:job
  $s = $j.steps[$j.index]
  try {
    $p = [Diagnostics.Process]::Start((New-StartInfo $s.file $s.args $s.cwd))
  } catch {
    Add-Log ("Cannot start: " + $_.Exception.Message + "`n")
    $j.done = $true; $j.rc = 1
    return
  }
  $j.proc = $p
  $j.pipes = @((New-Pipe $p.StandardOutput), (New-Pipe $p.StandardError))
  $j.exitedAt = $null
  # the command may quit before reading its input; that must not leave the job stuck
  try {
    if ($s.stdin) {
      $b = [Text.Encoding]::UTF8.GetBytes([string]$s.stdin)
      $p.StandardInput.BaseStream.Write($b, 0, $b.Length)
      $p.StandardInput.BaseStream.Flush()
    }
    $p.StandardInput.BaseStream.Close()
  } catch {}
}

function Update-Job {
  if (-not (Test-Running)) { return }
  $j = $script:job
  foreach ($pipe in $j.pipes) { Read-Pipe $pipe }
  if (-not $j.proc.HasExited) { return }
  if (-not $j.exitedAt) { $j.exitedAt = Get-Date }
  # a grandchild can keep the pipe open after the command itself has finished
  if (@($j.pipes | Where-Object { -not $_.eof }).Count -gt 0 -and ((Get-Date) - $j.exitedAt).TotalSeconds -lt 3) { return }
  $rc = $j.proc.ExitCode
  $s = $j.steps[$j.index]
  $last = ($j.index -ge $j.steps.Count - 1)
  if (-not $j.stopped -and -not $last -and ($rc -eq 0 -or $s.ignoreFail)) { $j.index++; Start-Step; return }
  $j.done = $true
  $j.rc = $rc
  if ($rc -eq 0 -and $j.purge) {
    try {
      $cfg = $env:USERPROFILE + '\.vercel'
      if ([IO.Directory]::Exists($cfg)) { Remove-Item -LiteralPath $cfg -Recurse -Force }
    } catch { Add-Log ("`n" + $_.Exception.Message + "`n") }
  }
  if ($j.action -eq 'uninstall' -and -not $j.stopped -and (Test-LoggedIn)) {
    # signing out did not work, so the login is still on this PC
    if ($rc -eq 0 -and $j.purge) {
      foreach ($p in Get-AuthPaths) {
        foreach ($f in @($p, (Join-Path (Split-Path -Parent $p) 'config.json'))) {
          try { if ([IO.File]::Exists($f)) { [IO.File]::Delete($f) } } catch { Add-Log ("`n" + $_.Exception.Message + "`n") }
        }
      }
    }
    if (Test-LoggedIn) { Add-Log "`n[kit] sign-in-left`n" } else { Add-Log "`n[kit] sign-in-removed-locally`n" }
  }
  if ($j.action -match '^(install|install-node|uninstall)\z') { $script:verCache = @{} }
  if ($rc -eq 0 -and $j.folder -and $j.action -match '^deploy-(preview|prod)\z') { Add-Published $j.folder }
}

function Stop-Tree($p) {
  if ($p -ne $null -and -not $p.HasExited) {
    try { & "$env:SystemRoot\System32\taskkill.exe" /PID $p.Id /T /F 2>&1 | Out-Null } catch {}
  }
}

function Stop-Job2 {
  if (Test-Running) { $script:job.stopped = $true; Stop-Tree $script:job.proc }
}

function Read-JobLog([long]$from) {
  Update-Job
  if ($from -lt $script:logBase) { $from = $script:logBase }
  $end = $script:logBase + $script:log.Length
  $text = ''
  if ($from -lt $end) { $text = $script:log.ToString([int]($from - $script:logBase), [int]($end - $from)) }
  $text = [regex]::Replace($text, "\x1b\[[0-9;?]*[ -/]*[@-~]", '')
  $text = [regex]::Replace($text, "\r(?!\n)", "`n")
  $o = @{ off = $end; text = $text; running = (Test-Running); rc = $null; action = ''; authUrl = ''; stopped = $false }
  if ($script:job) {
    $o.action = $script:job.action
    $o.stopped = $script:job.stopped
    if ($script:job.done) { $o.rc = $script:job.rc }
    if ($script:job.action -eq 'login') {
      $m = [regex]::Match($script:log.ToString(), 'https://vercel\.com/[A-Za-z0-9._~/?&=%+-]*(oauth|device|confirm|cli-login)[A-Za-z0-9._~/?&=%+-]*')
      if ($m.Success) { $o.authUrl = $m.Value }
    }
  }
  return $o
}

# ---------------------------------------------------------------- actions
$RxUrl = '^(https://)?[A-Za-z0-9_][A-Za-z0-9._-]{0,250}(/[A-Za-z0-9._~/-]{0,250})?\z'
$RxDomain = '^(?=.{1,253}\z)([A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z][A-Za-z0-9-]{1,62}\z'
$RxEnvName = '^[A-Za-z_][A-Za-z0-9_]{0,255}\z'
$RxTarget = '^(production|preview|development)\z'
$RxName = '^[A-Za-z0-9][A-Za-z0-9._-]{0,99}\z'
# Vercel project names: lower case only, no '---' (checked case-sensitively)
$RxSite = '^(?!.*---)[a-z0-9][a-z0-9._-]{0,99}\z'

# folder: 'no' (runs in an empty work folder), 'opt', 'yes', 'linked'
$Actions = @{
  'install' = 'no'; 'install-node' = 'no'; 'uninstall' = 'no'
  'whoami' = 'no'; 'login' = 'no'; 'logout' = 'no'; 'teams' = 'no'; 'switch' = 'no'
  'link' = 'yes'; 'pull' = 'linked'; 'deploy-preview' = 'yes'; 'deploy-prod' = 'yes'
  'redeploy' = 'no'; 'promote' = 'no'; 'rollback' = 'no'; 'remove' = 'no'; 'ls' = 'opt'; 'inspect' = 'no'; 'build-log' = 'no'; 'logs' = 'linked'
  'env-ls' = 'linked'; 'env-add' = 'linked'; 'env-rm' = 'linked'; 'env-pull' = 'linked'
  'domains-ls' = 'no'; 'domains-add' = 'opt'; 'domains-rm' = 'no'; 'dns-ls' = 'no'; 'alias' = 'no'
}

function Get-CleanUrl([string]$u) { return ($u -replace '^https://', '').TrimEnd('/') }

function Start-Action($body) {
  $action = [string]$body.action
  $a = $body.args
  if (-not $Actions.ContainsKey($action)) { return @{ err = 'action' } }
  if (Test-Running) { return @{ err = 'busy'; code = 409 } }

  $t = Get-Tools
  if ($action -eq 'install-node') { }
  elseif ($action -eq 'install') { if (-not $t.npm) { return @{ err = 'not_installed' } } }
  elseif ($action -eq 'uninstall') { if (-not $t.npm) { return @{ err = 'not_installed' } } }
  elseif (-not $t.vc) { return @{ err = 'not_installed' } }

  $url = [string]$a.url
  $name = [string]$a.name
  $domain = [string]$a.domain
  $target = [string]$a.target
  $project = [string]$a.project
  $value = [string]$a.value

  switch -regex ($action) {
    '^(redeploy|promote|rollback|remove|inspect|build-log|logs|alias)\z' { if ($url -notmatch $RxUrl) { return @{ err = 'url' } } }
    '^(domains-add|domains-rm|alias)\z' { if ($domain -notmatch $RxDomain) { return @{ err = 'domain' } } }
    '^dns-ls\z' { if ($domain -notmatch $RxDomain) { return @{ err = 'domain' } } }
    '^(env-add|env-rm)\z' {
      if ($name -notmatch $RxEnvName) { return @{ err = 'name' } }
      if ($target -notmatch $RxTarget) { return @{ err = 'target' } }
    }
    '^env-add\z' {
      # a number or a list would be saved as its printed form ("True", "a b")
      if ($a.value -isnot [string] -or -not $value) { return @{ err = 'value' } }
      # Vercel reads one block of standard input; more than this would be cut off without a word
      if ([Text.Encoding]::UTF8.GetByteCount($value) -gt 65536) { return @{ err = 'value_long' } }
    }
    '^switch\z' { if ($name -notmatch $RxName) { return @{ err = 'name' } } }
  }
  if ($project -and $project -notmatch $RxName) { return @{ err = 'name' } }

  $need = $Actions[$action]
  $folder = ''
  $linked = $false
  if ($need -ne 'no') {
    $r = Resolve-Folder ([string]$body.folder) $root
    if ($r.err) {
      if ($need -ne 'opt') { return @{ err = $r.err } }
    } else {
      $folder = $r.path
      $linked = Test-Linked $folder
    }
  }
  if ($need -eq 'linked' -and -not $linked) { return @{ err = 'not_linked' } }
  # "domains add <name>" alone only registers it on the account; naming the project is what connects the site
  if ($action -eq 'domains-add' -and -not $project) {
    if ($linked) {
      $info = Get-LinkInfo $folder
      $project = [string]$info.projectName
      if (-not $project) { $project = [string]$info.projectId }
    }
    if ($project -notmatch $RxName) { return @{ err = 'not_linked' } }
  }

  # Only what cannot be undone asks, with one button: deletes, overwriting a secret, uploading secret files.
  $ask = ($action -match '^(remove|domains-rm|env-rm)\z') -or ($action -eq 'env-add' -and $a.overwrite)
  if ($action -match '^deploy-' -and @(Get-SecretFiles $folder).Count) { $ask = $true }
  if ($ask -and ([string]$body.confirm) -cne 'OK') { return @{ err = 'confirm' } }
  if ($action -match '^(remove|domains-rm|env-rm)\z' -and (Test-OldVercel $t)) { return @{ err = 'old_vercel' } }

  # Linking again could point the folder at a new, empty project.
  if ($action -eq 'link' -and $linked) { return @{ err = 'already_linked' } }

  # A first upload links the folder by name first, so the command never has to guess or ask.
  $linkArgs = $null
  if ($action -eq 'link' -or ($action -match '^deploy-' -and -not $linked)) {
    $info = Get-LinkInfo $folder
    $siteName = [string]$a.siteName
    if (-not $siteName) { $siteName = [string]$info.projectName }
    if (-not $siteName) { $siteName = Get-SiteName $folder }
    if ($siteName -cnotmatch $RxSite) { return @{ err = 'sitename' } }
    $linkArgs = @('link', '--yes', '--project', $siteName)
    $team = [string]$info.orgId
    if ($team -cnotmatch '^team_[A-Za-z0-9]{1,90}\z') { $team = Get-SavedTeam }
    if ($team) { $linkArgs += @('--scope', $team) }
  }

  # keep the old values before "env pull" replaces the file; .vercel is never uploaded
  if ($action -eq 'env-pull' -and [IO.File]::Exists("$folder\.env.local")) {
    try {
      [void][IO.Directory]::CreateDirectory("$folder\.vercel")
      [IO.File]::Copy("$folder\.env.local", "$folder\.vercel\env-backup-$(Get-Date -Format 'yyyyMMdd-HHmmss-fff').local")
    } catch { return @{ err = 'backup' } }
  }

  $cwd = $neutral
  if ($folder) { $cwd = $folder }
  $vcArgs = $null
  switch ($action) {
    'whoami' { $vcArgs = @('whoami') }
    'login' { $vcArgs = @('login') }
    'logout' { $vcArgs = @('logout') }
    'teams' { $vcArgs = @('teams', 'ls') }
    'switch' { $vcArgs = @('switch', $name) }
    'link' { $vcArgs = $linkArgs }
    'pull' { $vcArgs = @('pull', '--yes') }
    'deploy-preview' { $vcArgs = @('deploy', '--yes') }
    'deploy-prod' { $vcArgs = @('deploy', '--prod', '--yes') }
    'redeploy' { $vcArgs = @('redeploy', $url) }
    'promote' { $vcArgs = @('promote', $url, '--yes') }
    'rollback' { $vcArgs = @('rollback', $url, '--yes') }
    'remove' { $vcArgs = @('remove', (Get-CleanUrl $url), '--confirm-name', (Get-CleanUrl $url)) }
    'ls' { $vcArgs = @('ls') }
    'inspect' { $vcArgs = @('inspect', $url) }
    'build-log' { $vcArgs = @('inspect', $url, '--logs') }
    'logs' { $vcArgs = @('logs', '--deployment', $url) }
    'env-ls' { $vcArgs = @('env', 'ls') }
    'env-add' {
      $vcArgs = @('env', 'add', $name, '--environment', $target, '--yes')
      if ($a.overwrite) { $vcArgs += '--force' }
    }
    'env-rm' { $vcArgs = @('env', 'rm', $name, '--environment', $target, '--confirm-name', $name) }
    'env-pull' { $vcArgs = @('env', 'pull', '--yes') }
    'domains-ls' { $vcArgs = @('domains', 'ls') }
    'domains-add' { $vcArgs = @('domains', 'add', $domain, $project) }
    'domains-rm' { $vcArgs = @('domains', 'rm', $domain, '--confirm-name', $domain) }
    'dns-ls' { $vcArgs = @('dns', 'ls', $domain) }
    'alias' { $vcArgs = @('alias', 'set', $url, $domain) }
  }

  $steps = @()
  if ($vcArgs) {
    $stdin = $null
    if ($action -eq 'env-add') { $stdin = $value }
    if ($linkArgs -and $action -ne 'link') { $steps += @{ file = $t.node; args = @($t.vc) + $linkArgs + @('--no-color'); cwd = $cwd; stdin = $null } }
    $steps += @{ file = $t.node; args = @($t.vc) + $vcArgs + @('--no-color'); cwd = $cwd; stdin = $stdin }
  } elseif ($action -eq 'install') {
    $steps += @{ file = $t.node; args = @($t.npm, 'install', '-g', 'vercel@latest', '--no-fund', '--no-audit'); cwd = $neutral }
  } elseif ($action -eq 'uninstall') {
    if ($t.vc) { $steps += @{ file = $t.node; args = @($t.vc, 'logout', '--no-color'); cwd = $neutral; ignoreFail = $true } }
    $steps += @{ file = $t.node; args = @($t.npm, 'uninstall', '-g', 'vercel', '--no-fund', '--no-audit'); cwd = $neutral }
  } elseif ($action -eq 'install-node') {
    $ps = $env:SystemRoot + '\System32\WindowsPowerShell\v1.0\powershell.exe'
    $steps += @{ file = $ps; args = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $lib 'install_node.ps1')); cwd = $neutral }
  }

  if ($folder) { Save-LastFolder $folder }
  $script:log = New-Object Text.StringBuilder
  $script:logBase = 0
  $script:job = @{ action = $action; folder = $folder; steps = $steps; index = 0; done = $false; rc = $null; stopped = $false
    proc = $null; pipes = @(); exitedAt = $null; purge = ($action -eq 'uninstall' -and [bool]$a.purge) }
  Start-Step
  return @{ ok = $true }
}

# ---------------------------------------------------------------- api
function Get-State($body) {
  $t = Get-Tools
  $nv = ''
  $major = 0
  if ($t.node) {
    $nv = Get-Version $t.node { Get-QuickOutput $t.node @('-v') }
    if ($nv -match '^v(\d+)') { $major = [int]$Matches[1] }
  }
  $raw = [string]$body.folder
  if (-not $raw) { $raw = Get-LastFolder }
  $folder = Get-FolderInfo $raw
  $folder.input = $raw
  if ($folder.ok -and $body.folder) { Save-LastFolder $folder.path }
  return @{
    node = @{ ok = ($major -ge $NodeNeeds); found = [bool]$t.node; version = $nv; needs = $NodeNeeds }
    vercel = @{ ok = [bool]$t.vc; version = (Get-VercelVersion $t); old = (Test-OldVercel $t) }
    npm = [bool]$t.npm
    loggedIn = (Test-LoggedIn)
    folder = $folder
    running = (Test-Running)
    kitDir = $root
  }
}

function Test-Net {
  $c = New-Object Net.Sockets.TcpClient
  try {
    $ar = $c.BeginConnect('api.vercel.com', 443, $null, $null)
    if (-not $ar.AsyncWaitHandle.WaitOne(3000)) { return $false }
    $c.EndConnect($ar)
    return $true
  } catch { return $false } finally { $c.Close() }
}

function Select-Folder([string]$start) {
  Add-Type -AssemblyName System.Windows.Forms
  $owner = New-Object Windows.Forms.Form
  $owner.TopMost = $true
  $owner.ShowInTaskbar = $false
  $owner.Opacity = 0
  $owner.StartPosition = 'CenterScreen'
  $dlg = New-Object Windows.Forms.FolderBrowserDialog
  $dlg.ShowNewFolderButton = $true
  if ($start -and [IO.Directory]::Exists($start)) { $dlg.SelectedPath = $start }
  try {
    $owner.Show()
    $owner.Activate()
    if ($dlg.ShowDialog($owner) -eq 'OK') { return $dlg.SelectedPath }
    return ''
  } finally { $owner.Close(); $dlg.Dispose() }
}

function Open-Request($body) {
  $kind = [string]$body.kind
  if ($kind -eq 'url') {
    $u = [string]$body.url
    if ($u -notmatch '^https://[A-Za-z0-9._~:/?#@!$&+,;=%-]+\z') { return @{ err = 'url' } }
    Open-Target $u '' $null
    return @{ ok = $true }
  }
  if ($kind -eq 'guide') {
    # Korean file name built from code points so this script stays ASCII
    $ko = (-join [char[]](0xC655, 0xCD08, 0xBCF4, 0xAC00, 0xC774, 0xB4DC)) + '.pdf'
    $f = Join-Path $root $ko
    if ([string]$body.lang -eq 'en') { $f = Join-Path $root 'GUIDE.en.pdf' }
    if (-not [IO.File]::Exists($f)) { $f = Join-Path $root 'README.pdf' }
    if (-not [IO.File]::Exists($f)) { return @{ err = 'none' } }
    Open-Target $f '' $null
    return @{ ok = $true }
  }
  $r = Resolve-Folder ([string]$body.folder) $root
  if ($r.err) { return @{ err = $r.err } }
  if ($kind -eq 'dir') { Open-Target 'explorer.exe' ('"' + $r.path + '"') $null; return @{ ok = $true } }
  if ($kind -eq 'terminal') {
    # interactive commands get a real console window
    $what = [string]$body.what
    if ($what -notmatch '^(dev|init)\z') { return @{ err = 'what' } }
    $t = Get-Tools
    if (-not $t.vc) { return @{ err = 'not_installed' } }
    Open-Target $env:ComSpec ('/k ""' + $t.node + '" "' + $t.vc + '" ' + $what + '"') $r.path
    return @{ ok = $true }
  }
  return @{ err = 'kind' }
}

function Send-Reply($ctx, [string]$body, [string]$type, [int]$code, [string]$csp) {
  $b = [Text.Encoding]::UTF8.GetBytes($body)
  $r = $ctx.Response
  $r.StatusCode = $code
  $r.ContentType = $type + '; charset=utf-8'
  $r.Headers.Add('Cache-Control', 'no-store')
  $r.Headers.Add('X-Content-Type-Options', 'nosniff')
  $r.Headers.Add('Referrer-Policy', 'no-referrer')
  if ($csp) { $r.Headers.Add('Content-Security-Policy', $csp) }
  $r.ContentLength64 = $b.Length
  $r.OutputStream.Write($b, 0, $b.Length)
  $r.OutputStream.Close()
}

function Send-Json($ctx, $o, [int]$code = 200) {
  Send-Reply $ctx (ConvertTo-Json -InputObject $o -Compress -Depth 6) 'application/json' $code ''
}

function Send-Result($ctx, $o) {
  if ($o.err) {
    $code = 400
    if ($o.code) { $code = $o.code }
    Send-Json $ctx @{ err = $o.err } $code
  } else { Send-Json $ctx $o }
}

function Read-Body($req) {
  $max = 262144
  if ($req.ContentLength64 -gt $max) { throw 'body-too-large' }
  # a request sent in pieces has no length up front, so stop reading at the limit
  $sr = New-Object IO.StreamReader($req.InputStream, [Text.Encoding]::UTF8)
  $buf = New-Object char[] ($max + 1)
  $n = $sr.ReadBlock($buf, 0, $buf.Length)
  if ($n -gt $max) { throw 'body-too-large' }
  $t = New-Object string($buf, 0, $n)
  if ($t) { return (ConvertFrom-Json -InputObject $t) }
  return $null
}

function Invoke-Api($ctx, [string]$path, $req) {
  if ($path -eq '/api/ping') { $script:lastPing = Get-Date; $script:byeAt = $null; Send-Json $ctx @{ ok = $true }; return }
  if ($path -eq '/api/bye') { $script:byeAt = Get-Date; Send-Json $ctx @{ ok = $true }; return }
  $script:lastPing = Get-Date
  # F5 also says goodbye; a window that goes on asking is still open
  $script:byeAt = $null
  if ($path -eq '/api/log') {
    $from = 0L
    [void][long]::TryParse([string]$req.QueryString['from'], [ref]$from)
    Send-Json $ctx (Read-JobLog $from); return
  }
  if ($path -eq '/api/net') { Send-Json $ctx @{ net = (Test-Net) }; return }
  if ($path -eq '/api/state' -and $req.HttpMethod -eq 'GET') { Send-Json $ctx (Get-State $null); return }
  if ($req.HttpMethod -ne 'POST') { Send-Json $ctx @{ err = 'method' } 405; return }
  $body = Read-Body $req
  switch ($path) {
    '/api/state' { Send-Json $ctx (Get-State $body) }
    '/api/run' { Send-Result $ctx (Start-Action $body) }
    '/api/stop' { Stop-Job2; Send-Json $ctx @{ ok = $true } }
    '/api/open' { Send-Result $ctx (Open-Request $body) }
    '/api/pickfolder' {
      $p = Select-Folder ([string]$body.start)
      $script:lastPing = Get-Date
      Send-Json $ctx @{ path = [string]$p }
    }
    '/api/quit' { $script:quit = $true; Send-Json $ctx @{ ok = $true } }
    default { Send-Json $ctx @{ err = 'route' } 404 }
  }
}

function Test-Exit {
  if (Test-Path -LiteralPath (Join-Path $dir 'abort')) { return $true }
  $now = Get-Date
  # after the PC sleeps, give the window time to report again before judging it gone
  if ($script:lastCheck -and ($now - $script:lastCheck).TotalSeconds -gt 60) { $script:lastPing = $now }
  $script:lastCheck = $now
  $closed = $script:quit -or ($script:byeAt -and (($now - $script:byeAt).TotalSeconds -gt 6)) -or
    ($script:browser -and $script:browser.HasExited -and (($now - $script:lastPing).TotalSeconds -gt 15)) -or
    (($now - $script:lastPing).TotalSeconds -gt 300)
  if (-not $closed) { return $false }
  if (-not (Test-Running)) { return $true }
  # a deploy or install is allowed to finish; commands that only wait are stopped
  if ($script:job.action -match '^(login|logs)\z') { Stop-Job2; return $true }
  return $false
}

try {
  [void][IO.Directory]::CreateDirectory($neutral)
  $page = [IO.File]::ReadAllText((Join-Path $lib 'dashboard.html'), [Text.Encoding]::UTF8)
  if ($page.Length -lt 500) { throw 'page-missing' }
  $exe = Find-Browser
  if (-not $exe) { throw 'no-browser' }
  $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
  $tb = New-Object byte[] 16
  $rng.GetBytes($tb)
  $token = -join ($tb | ForEach-Object { $_.ToString('x2') })
  $port = 0
  for ($i = 0; $i -lt 40 -and -not $script:listener; $i++) {
    $try = Get-Random -Minimum 20000 -Maximum 60000
    $l = New-Object System.Net.HttpListener
    $l.Prefixes.Add('http://127.0.0.1:' + $try + '/')
    try { $l.Start(); $script:listener = $l; $port = $try } catch { $l.Close() }
  }
  if (-not $script:listener) { throw 'no-port' }
  $tab = [string]$env:VKIT_TAB
  if ($tab -notmatch '^[a-z]{1,16}\z') { $tab = 'home' }
  $prof = Join-Path $dir 'profile'
  $argStr = '--app=http://127.0.0.1:' + $port + '/?k=' + $token + ' --user-data-dir="' + $prof + '" --no-first-run --no-default-browser-check --window-size=1200,900'
  if (Test-Path -LiteralPath (Join-Path $dir 'abort')) { throw 'aborted' }
  $script:browser = Open-Browser $exe $argStr
  Write-Mark 'ready' ([string]$port + ' ' + $token)

  $ar = $null
  while ($true) {
    if (-not $ar) { $ar = $script:listener.BeginGetContext($null, $null) }
    $got = $ar.AsyncWaitHandle.WaitOne(200)
    Update-Job
    if (-not $got) {
      if (Test-Exit) { break }
      continue
    }
    $ctx = $script:listener.EndGetContext($ar)
    $ar = $null
    try {
      $req = $ctx.Request
      $path = $req.Url.AbsolutePath
      $okHost = ($req.Headers['Host'] -eq ('127.0.0.1:' + $port))
      $k = $req.QueryString['k']
      if (-not $k) { $k = $req.Headers['X-Kit-Token'] }
      if (-not $okHost -or $k -cne $token) {
        Send-Reply $ctx '{"err":"auth"}' 'application/json' 403 ''
      } elseif ($path -eq '/') {
        $nonce = [Guid]::NewGuid().ToString('N')
        $html = $page.Replace('__KIT_TOKEN__', $token).Replace('__KIT_NONCE__', $nonce).Replace('__KIT_TAB__', $tab)
        $csp = "default-src 'none'; script-src 'nonce-" + $nonce + "'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; base-uri 'none'; form-action 'none'"
        Send-Reply $ctx $html 'text/html' 200 $csp
      } elseif ($path.StartsWith('/api/')) {
        Invoke-Api $ctx $path $req
      } else {
        Send-Reply $ctx '' 'text/plain' 404 ''
      }
    } catch {
      try { Send-Json $ctx @{ err = 'server'; detail = [string]$_.Exception.Message } 500 } catch {}
    }
    if (Test-Exit) { break }
  }
} catch {
  Write-Mark 'fail' ([string]$_.Exception.Message)
} finally {
  try { if ($script:listener) { $script:listener.Stop(); $script:listener.Close() } } catch {}
  try { Stop-Job2 } catch {}
  try { Stop-Tree $script:browser } catch {}
  try { Start-Sleep -Milliseconds 800; Remove-Item -LiteralPath $dir -Recurse -Force -ErrorAction SilentlyContinue } catch {}
}
