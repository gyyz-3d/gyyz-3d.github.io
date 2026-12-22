# 百度收录 Skill —— CLI 安装器（Windows x64）
#
# 从站平 CDN 下载 CLI，用同目录 checksums.txt 校验 sha256，打印 CLI=<绝对路径>。
# 用法：powershell -ExecutionPolicy Bypass -File scripts\install.ps1
param(
    [string]$Base = "https://zhanzhang.cdn.bcebos.com/skill/bin"
)

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

if ($env:PROCESSOR_ARCHITECTURE -in @("ARM64", "arm64")) {
    Write-Error "当前平台不在支持范围（Windows 仅提供 x64 产物）"
    exit 2
}

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$name = "baidu-seo-cli-windows-amd64.exe"
$dest = Join-Path $dir $name
$sums = Join-Path $dir "checksums.txt"

Write-Host "==> 下载 $Base/$name"
Invoke-WebRequest -UseBasicParsing -Uri "$Base/$name" -OutFile $dest
Write-Host "==> 下载 checksums.txt"
Invoke-WebRequest -UseBasicParsing -Uri "$Base/checksums.txt" -OutFile $sums

$line = Select-String -Path $sums -Pattern " $([regex]::Escape($name))$" | Select-Object -First 1
if (-not $line) {
    Write-Error "checksums.txt 中没有 $name 的记录"
    exit 3
}
$want = $line.Line.Split()[0].ToLower()
$got = (Get-FileHash -Algorithm SHA256 -Path $dest).Hash.ToLower()
if ($want -ne $got) {
    Write-Error "sha256 校验失败：期望 $want，实际 $got"
    exit 3
}

Write-Host "CLI=$dest"
