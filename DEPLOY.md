# XHS RPA 部署指南

## 一、环境要求

| 软件 | 最低版本 | 用途 |
|------|---------|------|
| Python | 3.11+ | 后端运行 |
| Node.js | 18+ | 仅开发时需要（部署包已包含构建好的前端） |
| Git | 任意 | 代码管理（可选） |
| ADB | 任意 | 连接手机 |

## 二、快速部署（推荐）

### 方式一：一键脚本（需要先手动安装 Python、Git、ADB）

```powershell
# 管理员 PowerShell 运行
cd C:\xhs_rpa
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

脚本会自动完成：依赖安装、前端构建、注册开机自启、启动服务。

### 方式二：手动部署

```powershell
# 1. 解压到 C:\xhs_rpa

# 2. 安装 Python 依赖
pip install -r requirements.txt

# 3. 启动服务
python main.py
```

启动后访问 http://localhost:8080

- 账号: sysadmin
- 密码: changeme

## 三、服务管理

```powershell
# 启动
Start-ScheduledTask -TaskName 'XHS_RPA'

# 停止
Stop-ScheduledTask -TaskName 'XHS_RPA'

# 查看状态
Get-ScheduledTask -TaskName 'XHS_RPA'

# 或使用管理脚本
.\scripts\ctl.ps1 start
.\scripts\ctl.ps1 stop
.\scripts\ctl.ps1 restart
.\scripts\ctl.ps1 status
.\scripts\ctl.ps1 logs
```

## 四、首次使用流程

### 4.1 添加设备（手机）

1. 打开 http://localhost:8080，登录
2. 左侧菜单 → 设备管理 → 添加设备
3. 填写手机的 VPN IP（如 10.0.0.2）和 ADB 端口（默认 5555）
4. 点击「测试连接」确认 ADB 可达
5. 填写该手机的小红书账号昵称

### 4.2 配置 LLM 提供商

1. 左侧菜单 → AI 配置 → LLM 提供商 → 添加提供商
2. 选择类型（OpenAI兼容/Claude/通义千问/自定义）
3. 填写 API Key、模型名称、API 地址
4. 优先级越小越优先，第一个失败会自动尝试下一个
5. 点击「测试」验证连通性

### 4.3 查看/编辑提示词模板

1. 左侧菜单 → AI 配置 → 提示词模板
2. 系统预置了 4 套模板：客服通用、引流获客、评论回复、随意闲聊
3. 可新建自定义模板，每个设备可绑定不同模板

### 4.4 开启自动回复

1. 左侧菜单 → AI 配置 → 自动回复设置
2. 打开「全局开关」
3. 调整风控参数（回复间隔、日上限、活跃时段等）
4. 保存

### 4.5 查看会话

1. 左侧菜单 → 会话列表
2. 可按设备、类型筛选
3. 点击会话进入详情，查看消息历史
4. 可手动回复或让 AI 生成回复

## 五、消息采集机制

系统通过 ADB + UI 自动化定时扫描手机上的小红书私信列表，自动识别和处理新消息。

### 5.1 采集流程

```
定时轮询 → 扫描私信列表（支持多屏滚动）→ 提取未读数 → 优先处理有未读的会话
         → 进入聊天详情（支持多屏滚动）→ 差异比对识别新消息 → 保存 → 触发自动回复
```

### 5.2 多屏滚动采集

- **私信列表**：自动向下滚动，采集所有会话（最多滚动 10 次，连续 3 次无新内容停止）
- **聊天消息**：自动向上滚动加载历史消息（最多滚动 15 次，连续 3 次无新消息停止）
- 通过内容去重避免重复采集

### 5.3 未读数识别

- 自动读取每个会话右侧的未读角标数字（红色圆圈内的数字）
- 有未读的会话优先处理，无未读的会话跳过深度采集
- 未读数同步写入数据库，可在会话列表中查看

### 5.4 新消息判定

- 将扫描到的消息内容与数据库中最近 20 条消息做比对
- 精确匹配 + 模糊匹配（相似度阈值 0.85），避免重复入库

## 六、手机端准备

每台手机需要：

1. 开启 **开发者选项 → USB 调试 → 无线调试**
2. 安装 **WireGuard App**，导入 VPN 配置（从 tailscale_copy 管理面板获取二维码）
3. 安装指定版本的 **小红书 App**，登录账号
4. 关闭自动锁屏（或设为最长时间）
5. 保持充电状态
6. ADB 首次连接时，手机上点击「始终允许调试」

## 七、配置文件说明

`config.yaml` 主要配置项：

```yaml
server:
  port: 8080                    # Web 服务端口

auto_reply:
  enabled: false                # 自动回复全局开关

anti_risk:
  reply_interval_base: 30       # 回复基础间隔（秒）
  reply_interval_random: 90     # 随机加 0-90 秒
  daily_reply_limit: 50         # 每账号每天最多回复数
  active_hours_start: 8         # 活跃开始时间
  active_hours_end: 23          # 活跃结束时间
```

完整配置项见 config.yaml 文件注释。

## 八、常见问题

**Q: ADB 连接不上手机？**
- 确认手机和电脑在同一 VPN 网段
- 确认手机已开启无线调试
- 运行 `adb connect 10.0.0.2:5555` 手动测试

**Q: AI 回复失败？**
- 检查 LLM 提供商的 API Key 是否正确
- 检查 API 地址是否可访问
- 查看操作日志（系统设置页面）

**Q: 如何添加更多手机？**
- 在 tailscale_copy 管理面板添加设备，获取 VPN 配置
- 手机安装 WireGuard 并导入配置
- 在 XHS RPA 设备管理中添加该设备

**Q: 数据库在哪里？**
- 默认路径: `./data/xhs_rpa.db`
- 建议定期备份此文件

## 九、目录结构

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
│   └── dist/            #   构建产物（已包含）
├── scripts/             # 部署脚本
├── deploy/              # Docker 配置
└── data/                # 数据目录（自动创建）
```
