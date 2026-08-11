# 音视频转录 Agent 运行手册

## 固定参数

- Hermes profile：`audio-video-transcription`
- Hermes home：`%LOCALAPPDATA%\hermes-audio-video-transcription`
- Hermes API：`http://127.0.0.1:8643/v1`
- Hermes health：`http://127.0.0.1:8643/health`
- APIMart Base URL：`https://api.apimart.ai/v1`
- 飞书应用：`音视频转录 Agent`
- 飞书测试群：`音视频转录 Agent 测试群`

## 密钥规则

APIMart API Key、Hermes API Key、飞书 App Secret 和访问令牌只能保存在本机忽略文件或 Hermes profile 的秘密配置中。不得把秘密粘贴到聊天、命令行参数、日志、Git 暂存区或提交中。

聊天记录中曾暴露的 APIMart Key 必须先在 APIMart 控制台撤销，再在本机交互式输入替代 Key。

Hermes 0.20.0 会按自定义 API 域名推导供应商专属变量。APIMart Key 在 profile `.env` 中必须同时映射为 `APIMART_API_KEY`；否则 Hermes 会为非 OpenAI 域名使用无密钥占位符并收到 401。不得把真实值写入本仓库。

## Hermes 配置

- Profile：`audio-video-transcription`
- Provider：`custom`
- Model：`claude-sonnet-4-6`
- Base URL：`https://api.apimart.ai/v1`
- API Server 变量保存在 profile `.env`，监听 `127.0.0.1:8643`
- `database.journal_mode`：`delete`，用于规避当前 Python SQLite 版本的 WAL-reset 风险

## 启动 Hermes

```powershell
.\scripts\start_hermes.ps1
```

该命令以前台方式运行，不安装 Windows 登录启动项或计划任务。

## 健康检查

```powershell
Invoke-RestMethod http://127.0.0.1:8643/health
```

预期返回 JSON，且 `status` 为 `ok`。

## 停止

在运行 Hermes 或桥接服务的终端中按 `Ctrl+C`，等待进程正常退出。
