# ZBrush 批量镜像（BatchMirror）安装 / 卸载脚本，由 install.bat、uninstall.bat 调用。
# 用法: install.ps1 [zh|en|ja] [-uninstall] [ZBrush 安装目录 ...]
# 2022/2024 用 build\<语言>\2022 版，2025/2026 用 2025 版；同目录放一个比 .txt 旧的 .zsc，ZBrush 启动时自动编译。
# 2026.1 起插件放用户目录 %APPDATA%\Maxon\<安装文件夹名>_<哈希>\ZStartup\ZPlugs64（按 installpath.txt 对应安装目录），
# 找不到时放安装目录 ZData\ZPlugs64。另把 ZBrush 自带的 ZFileUtils64.dll 复制到 BatchMirrorData（复制后给子工具改回原名要用）。
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$lang = 'zh'; $extra = @(); $remove = $false
foreach ($a in $args) {
  if ($a -eq 'zh' -or $a -eq 'en' -or $a -eq 'ja') { $lang = $a } elseif ($a -eq '-uninstall') { $remove = $true } elseif ($a) { $extra += $a }
}
Write-Host '== ZBrush 批量镜像 / Batch Mirror ==' -ForegroundColor Cyan

function Find-ZBrush {
  $list = New-Object System.Collections.Generic.List[string]
  if ($extra.Count) {
    foreach ($a in $extra) {
      if (Test-Path -LiteralPath (Join-Path $a 'ZBrush.exe')) { $list.Add((Resolve-Path -LiteralPath $a).Path) }
      else { Write-Host "这个文件夹里没有 ZBrush.exe：$a" -ForegroundColor Yellow }
    }
    return $list
  }
  $roots = @()
  foreach ($d in Get-PSDrive -PSProvider FileSystem) {
    if (-not $d.Root -or -not (Test-Path $d.Root)) { continue }
    $roots += $d.Root
    foreach ($pf in 'Program Files', 'Program Files (x86)') { $p = Join-Path $d.Root $pf; if (Test-Path $p) { $roots += $p } }
  }
  foreach ($r in $roots) {
    Get-ChildItem -LiteralPath $r -Directory -ErrorAction SilentlyContinue | ForEach-Object {
      if (Test-Path -LiteralPath (Join-Path $_.FullName 'ZBrush.exe')) { $list.Add($_.FullName) }
      Get-ChildItem -LiteralPath $_.FullName -Directory -ErrorAction SilentlyContinue | ForEach-Object {
        if (Test-Path -LiteralPath (Join-Path $_.FullName 'ZBrush.exe')) { $list.Add($_.FullName) }
      }
    }
  }
  return $list | Select-Object -Unique
}

function Get-ZbVersion([string]$z) {
  try { if ((Get-Item -LiteralPath (Join-Path $z 'ZBrush.exe')).VersionInfo.ProductVersion -match '(20\d\d)') { return [int]$Matches[1] } } catch {}
  if ((Split-Path $z -Leaf) -match '(20\d\d)') { return [int]$Matches[1] }
  return 0
}

# 2026.1+ 的用户插件目录：%APPDATA%\Maxon\*\installpath.txt 写的是这个安装目录
function Get-UserPlugDir([string]$z) {
  $maxon = Join-Path $env:APPDATA 'Maxon'
  if (-not (Test-Path -LiteralPath $maxon)) { return $null }
  $want = $z.TrimEnd('\').ToLowerInvariant()
  foreach ($d in Get-ChildItem -LiteralPath $maxon -Directory -ErrorAction SilentlyContinue) {
    $f = Join-Path $d.FullName 'installpath.txt'
    if (Test-Path -LiteralPath $f) {
      $p = ((Get-Content -LiteralPath $f -Raw -ErrorAction SilentlyContinue) -replace "`0", '').Trim().TrimEnd('\').ToLowerInvariant()
      if ($p -eq $want) { return (Join-Path $d.FullName 'ZStartup\ZPlugs64') }
    }
  }
  return $null
}

if (Get-Process ZBrush -ErrorAction SilentlyContinue) {
  Write-Host '请先关闭 ZBrush，再运行一次。 / Close ZBrush first.' -ForegroundColor Yellow
  if (-not $env:BM_ALLOW_RUNNING) { exit 1 }
}

$done = 0; $failed = 0
foreach ($z in (Find-ZBrush)) {
  $old = Join-Path $z 'ZStartup\ZPlugs64'
  $new = Join-Path $z 'ZData\ZPlugs64'
  $targets = @()      # 可能装过的位置（卸载、清旧版都要看）
  if (Test-Path -LiteralPath $old) { $targets += $old; $plug = $old; $macro = Join-Path $old 'MacroData' }
  elseif (Test-Path -LiteralPath $new) {
    $user = Get-UserPlugDir $z
    $targets += $new
    if ($user) { $targets += $user; $plug = $user } else { $plug = $new }
    $macro = Join-Path $new 'MacroData'
  } else { continue }
  try {
    foreach ($t in $targets) {
      foreach ($f in 'BatchMirror.txt', 'BatchMirror.zsc', 'zz_BatchMirror.txt', 'zz_BatchMirror.zsc') { $p = Join-Path $t $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force } }
      $data = Join-Path $t 'BatchMirrorData'; if (Test-Path -LiteralPath $data) { Remove-Item -LiteralPath $data -Recurse -Force }
    }
    if ($remove) { Write-Host "已卸载：$z"; $done++; continue }
    New-Item -ItemType Directory -Force -Path $plug | Out-Null
    $major = Get-ZbVersion $z
    $build = if ($major -gt 0 -and $major -le 2024) { '2022' } else { '2025' }
    # zz_ 前缀：排在子工具大师之后加载，按钮才能挂进它的面板
    $txt = Join-Path $plug 'zz_BatchMirror.txt'; $zsc = Join-Path $plug 'zz_BatchMirror.zsc'
    Copy-Item -LiteralPath (Join-Path $root "build\$lang\$build\BatchMirror.txt") $txt -Force
    (Get-Item -LiteralPath $txt).LastWriteTime = Get-Date
    Copy-Item -LiteralPath (Join-Path $root "build\$lang\seed.zsc") $zsc -Force
    (Get-Item -LiteralPath $zsc).LastWriteTime = (Get-Date).AddDays(-1)
    $dll = Join-Path $macro 'ZFileUtils64.dll'
    if (Test-Path -LiteralPath $dll) {
      $data = Join-Path $plug 'BatchMirrorData'
      New-Item -ItemType Directory -Force -Path $data | Out-Null
      Copy-Item -LiteralPath $dll (Join-Path $data 'ZFileUtils64.dll') -Force
    } else { Write-Host "  没找到 $dll：复制出的 Tool 里有一个子工具名会带 _1，需要手动改回。" -ForegroundColor Yellow }
    Write-Host "已安装：$plug  （ZBrush $major，$lang）" -ForegroundColor Green
    $done++
  } catch {
    $failed++
    Write-Host "写不进去：$plug  $_" -ForegroundColor Red
    Write-Host '  请右键 install.bat（或 uninstall.bat），选「以管理员身份运行」。'
  }
}
if ($done -eq 0 -and $failed -eq 0) {
  $bat = if ($remove) { 'uninstall.bat' } else { 'install.bat' }
  Write-Host "没有自动找到 ZBrush。请把 ZBrush 的安装文件夹拖到 $bat 上再运行一次。" -ForegroundColor Yellow
  exit 1
}
if ($done -and -not $remove) {
  Write-Host ''
  if ($lang -eq 'zh') { Write-Host '重新打开 ZBrush，在「Z插件 -> 子工具大师」面板最下面使用（没有子工具大师时在「Z插件 -> 批量镜像」）。' } elseif ($lang -eq 'ja') { Write-Host 'ZBrush を起動し「Zプラグイン > SubTool Master」パネルの一番下で使います（SubTool Master がない場合は「Zプラグイン > 一括ミラー」）。' } else { Write-Host 'Start ZBrush and open ZPlugin > SubTool Master (bottom of the panel; ZPlugin > Batch Mirror if SubTool Master is missing).' }
}
exit $failed
