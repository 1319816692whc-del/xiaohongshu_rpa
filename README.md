# XHS RPA - 小红书多账号自动化管理系统

基于 ADB + UI 自动化的小红书私信管理工具，支持多设备、AI 自动回复、风控策略。

## 功能特性

- **多设备管理**: 通过 ADB 无线连接多台手机，统一管理小红书账号
- **私信采集**: 自动扫描私信列表，支持多屏滚动，识别未读消息
- **AI 自动回复**: 支持 OpenAI / Claude / 通义千问等 LLM，自动生成回复
- **风控策略**: 回复间隔、日上限、活跃时段、内容去重、自动休息
- **提示词模板**: 预置客服、引流、评论回复、闲聊等多套模板
- **Web 管理界面**: Vue 3 + Element Plus 构建的管理后台

## 快速部署

### 环境要求

| 软件 | 最低版本 | 用途 |
|------|---------|------|
| Python | 3.11+ | 后端运行 |
| Node.js | 18+ | 前端构建 |
| ADB | 任意 | 连接手机 |

### 一键部署（Windows）

```powershell
# 管理员 PowerShell 运行
irm https://raw.githubusercontent.com/1319816692whc-del/xiaohongshu_rpa/master/scripts/setup.ps1 | iex
```

### 手动部署

```powershell
git clone https://github.com/1319816692whc-del/xiaohongshu_rpa.git
cd xiaohongshu_rpa
pip install -r requirements.txt
cd web && npm install && npm run build && cd ..
python main.py
```

启动后访问 http://localhost:8080

- 默认账号: `sysadmin`
- 默认密码: `changeme`（请在 config.yaml 中修改）

## 手机端准备

每台手机需要：

1. 开启 **开发者选项 → USB 调试 → 无线调试**
2. 安装指定版本的 **小红书 App**，登录账号
3. 关闭自动锁屏（或设为最长时间）
4. ADB 首次连接时，手机上点击「始终允许调试」

## 配置说明

编辑 `config.yaml`：

```yaml
server:
  port: 8080                    # Web 服务端口

admin:
  username: "sysadmin"          # 管理员账号
  password: "your_password"     # 管理员密码

auto_reply:
  enabled: false                # 自动回复全局开关

anti_risk:
  reply_interval_base: 30       # 回复基础间隔（秒）
  daily_reply_limit: 50         # 每账号每天最多回复数
  active_hours_start: 8         # 活跃开始时间
  active_hours_end: 23          # 活跃结束时间
```

## 目录结构

```
xhs_rpa/
├── main.py              # 入口
├── config.yaml          # 配置文件
├── requirements.txt     # Python 依赖
├── app/                 # 后端代码
│   ├── routers/         #   API 路由
│   ├── services/        #   业务逻辑
│   └── models.py        #   数据模型
├── web/                 # 前端代码
├── scripts/             # 部署脚本
└── deploy/              # Docker 配置
```

## Docker 部署

```powershell
cd deploy
docker-compose up -d
```

## 服务管理

```powershell
.\scripts\ctl.ps1 start    # 启动
.\scripts\ctl.ps1 stop     # 停止
.\scripts\ctl.ps1 restart  # 重启
.\scripts\ctl.ps1 status   # 查看状态
.\scripts\ctl.ps1 logs     # 查看日志
```

## 许可证

MIT License
