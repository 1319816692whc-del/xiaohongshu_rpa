# XHS RPA Windows 一键部署脚本
# 管理员 PowerShell 运行: irm https://raw.githubusercontent.com/1319816692whc-del/xiaohongshu_rpa/master/scripts/setup.ps1 | iex

$ErrorActionPreference = "Stop"
$REPO_URL = "https://github.com/1319816692whc-del/xiaohongshu_rpa.git"
$INSTALL_DIR = "C:\xhs_rpa"
$PYTHON_MIN_VERSION = "3.11"
$NODE_MIN_VERSION = "18"

function Write-Step { param($msg) Write-Host "`n=== $msg ===" -ForegroundColor Cyan }
function Write-Ok { param($msg) Write-Host "  [OK] $msg" -ForegroundColor Green }
function Write-Warn { param($msg) Write-Host "  [WARN] $msg" -ForegroundColor Yellow }
function Write-Fail { param($msg) Write-Host "  [FAIL] $msg" -ForegroundColor Red }

# 检查管理员权限
Write-Step "检查管理员权限"
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Fail "请以管理员身份运行此脚本！"
    exit 1
}
Write-Ok "管理员权限确认"

# 检查/安装 Python
Write-Step "检查 Python"
$python = $null
foreach ($cmd in @("python", "python3", "py")) {
    try {
        $ver = & $cmd --version 2>&1
        if ($ver -match "Python (\d+\.\d+)") {
            $v = [version]$Matches[1]
            if ($v -ge [version]$PYTHON_MIN_VERSION) {
                $python = $cmd
                Write-Ok "Python $v 已安装 ($cmd)"
                break
            }
        }
    } catch {}
}
if (-not $python) {
    Write-Warn "Python $PYTHON_MIN_VERSION+ 未找到，正在下载安装..."
    $pyUrl = "https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe"
    $pyInstaller = "$env:TEMP\python-installer.exe"
    Invoke-WebRequest -Uri $pyUrl -OutFile $pyInstaller
    Start-Process -FilePath $pyInstaller -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait
    $python = "python"
    Write-Ok "Python 已安装"
}

# 检查/安装 Node.js
Write-Step "检查 Node.js"
$nodeOk = $false
try {
    $nodeVer = & node --version 2>&1
    if ($nodeVer -match "v(\d+)") {
        if ([int]$Matches[1] -ge [int]$NODE_MIN_VERSION) {
            $nodeOk = $true
            Write-Ok "Node.js $nodeVer 已安装"
        }
    }
} catch {}
if (-not $nodeOk) {
    Write-Warn "Node.js $NODE_MIN_VERSION+ 未找到，正在下载安装..."
    $nodeUrl = "https://nodejs.org/dist/v20.15.0/node-v20.15.0-x64.msi"
    $nodeInstaller = "$env:TEMP\node-installer.msi"
    Invoke-WebRequest -Uri $nodeUrl -OutFile $nodeInstaller
    Start-Process msiexec.exe -ArgumentList "/i $nodeInstaller /quiet" -Wait
    Write-Ok "Node.js 已安装"
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
}

# 检查/安装 Git
Write-Step "检查 Git"
$gitOk = $false
try { & git --version 2>&1 | Out-Null; $gitOk = $true; Write-Ok "Git 已安装" } catch {}
if (-not $gitOk) {
    Write-Warn "Git 未找到，正在下载安装..."
    $gitUrl = "https://github.com/git-for-windows/git/releases/download/v2.45.0.windows.1/Git-2.45.0-64-bit.exe"
    $gitInstaller = "$env:TEMP\git-installer.exe"
    Invoke-WebRequest -Uri $gitUrl -OutFile $gitInstaller
    Start-Process -FilePath $gitInstaller -ArgumentList "/VERYSILENT /NORESTART" -Wait
    Write-Ok "Git 已安装"
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
}

# 检查/安装 ADB
Write-Step "检查 ADB"
$adbOk = $false
try { & adb version 2>&1 | Out-Null; $adbOk = $true; Write-Ok "ADB 已安装" } catch {}
if (-not $adbOk) {
    Write-Warn "ADB 未找到，正在下载..."
    $adbUrl = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
    $adbZip = "$env:TEMP\platform-tools.zip"
    $adbDir = "C:\platform-tools"
    Invoke-WebRequest -Uri $adbUrl -OutFile $adbZip
    Expand-Archive -Path $adbZip -DestinationPath "C:\" -Force
    $env:Path += ";$adbDir"
    [System.Environment]::SetEnvironmentVariable("Path", $env:Path + ";$adbDir", "Machine")
    Write-Ok "ADB 已安装"
}

# 克隆项目
Write-Step "克隆项目代码"
if (Test-Path $INSTALL_DIR) {
    Write-Ok "项目目录已存在，拉取最新代码..."
    Set-Location $INSTALL_DIR
    git pull
} else {
    git clone $REPO_URL $INSTALL_DIR
    Set-Location $INSTALL_DIR
}
Write-Ok "代码就绪"

# 安装 Python 依赖
Write-Step "安装 Python 依赖"
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt
Write-Ok "Python 依赖安装完成"

# 构建前端
Write-Step "构建前端"
Set-Location "$INSTALL_DIR\web"
npm install
npm run build
Set-Location $INSTALL_DIR
Write-Ok "前端构建完成"

# 创建数据目录
New-Item -ItemType Directory -Force -Path "$INSTALL_DIR\data" | Out-Null

# 创建 Windows 计划任务（开机自启）
Write-Step "配置开机自启"
$taskName = "XHS_RPA"
$pythonPath = (Get-Command $python).Source
$action = New-ScheduledTaskAction -Execute $pythonPath -Argument "main.py" -WorkingDirectory $INSTALL_DIR
$trigger = New-ScheduledTaskTrigger -AtStartup
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartInterval (New-TimeSpan -Minutes 1) -RestartCount 3
$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

try { Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue } catch {}
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "XHS RPA 小红书自动化管理系统"
Write-Ok "开机自启已配置"

# 启动服务
Write-Step "启动 XHS RPA 服务"
Start-ScheduledTask -TaskName $taskName
Start-Sleep -Seconds 3

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "  XHS RPA 部署完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  访问地址: http://localhost:8080"
Write-Host "  默认账号: sysadmin"
Write-Host "  默认密码: changeme"
Write-Host ""
Write-Host "  服务管理:" -ForegroundColor Cyan
Write-Host "    启动: Start-ScheduledTask -TaskName 'XHS_RPA'"
Write-Host "    停止: Stop-ScheduledTask -TaskName 'XHS_RPA'"
Write-Host "    状态: Get-ScheduledTask -TaskName 'XHS_RPA'"
Write-Host ""
Write-Host "  项目目录: $INSTALL_DIR"
Write-Host ""
