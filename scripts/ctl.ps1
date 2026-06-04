# XHS RPA 服务管理脚本
# 用法: .\scripts\ctl.ps1 start|stop|restart|status|logs

param(
    [Parameter(Position=0)]
    [ValidateSet("start", "stop", "restart", "status", "logs")]
    [string]$Action = "status"
)

$taskName = "XHS_RPA"
$installDir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

switch ($Action) {
    "start" {
        Write-Host "启动 XHS RPA..." -ForegroundColor Cyan
        Start-ScheduledTask -TaskName $taskName
        Start-Sleep -Seconds 2
        $state = (Get-ScheduledTask -TaskName $taskName).State
        Write-Host "状态: $state"
    }
    "stop" {
        Write-Host "停止 XHS RPA..." -ForegroundColor Cyan
        Stop-ScheduledTask -TaskName $taskName
        Write-Host "已停止"
    }
    "restart" {
        Write-Host "重启 XHS RPA..." -ForegroundColor Cyan
        Stop-ScheduledTask -TaskName $taskName
        Start-Sleep -Seconds 2
        Start-ScheduledTask -TaskName $taskName
        Start-Sleep -Seconds 2
        $state = (Get-ScheduledTask -TaskName $taskName).State
        Write-Host "状态: $state"
    }
    "status" {
        $task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
        if ($task) {
            Write-Host "任务名: $($task.TaskName)"
            Write-Host "状态: $($task.State)"
            Write-Host "上次运行: $((Get-ScheduledTaskInfo -TaskName $taskName).LastRunTime)"
        } else {
            Write-Host "计划任务不存在，请先运行 setup.ps1" -ForegroundColor Yellow
        }

        # 检查端口
        $port = Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue
        if ($port) {
            Write-Host "端口 8080: 监听中" -ForegroundColor Green
        } else {
            Write-Host "端口 8080: 未监听" -ForegroundColor Red
        }
    }
    "logs" {
        $logFile = Join-Path $installDir "data\xhs_rpa.log"
        if (Test-Path $logFile) {
            Get-Content $logFile -Tail 50
        } else {
            Write-Host "日志文件不存在: $logFile" -ForegroundColor Yellow
        }
    }
}
