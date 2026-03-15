# Mini-OpenClaw 🦞

> 一个只有 ~200 行代码的最小化多通道 AI 网关

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 特性

- 🌐 **WebSocket 通信** - 实时消息推送
- 📱 **多客户端支持** - 同时连接多个客户端
- 💬 **会话管理** - 多会话隔离
- 🤖 **Agent 接口** - 可接入真实 LLM
- 🔌 **通道扩展** - 预留通道接口

## 快速开始

```bash
# 克隆
git clone https://github.com/kuuila/mini-openclaw.git
cd mini-openclaw

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install websockets flask

# 启动
python main.py
```

服务启动：
- **HTTP API**: http://localhost:18789
- **WebSocket**: ws://localhost:18790

## API 使用

### 健康检查
```bash
curl http://localhost:18789/health
```

### 广播消息
```bash
curl -X POST http://localhost:18789/send \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello!"}'
```

### 查看会话
```bash
curl http://localhost:18789/sessions
```

### WebSocket 连接（JavaScript）
```javascript
const ws = new WebSocket('ws://localhost:18790');

ws.onopen = () => console.log('Connected!');

ws.onmessage = (e) => {
  const data = JSON.parse(e.data);
  console.log(data);
};

// 发送消息
ws.send(JSON.stringify({
  type: 'message',
  text: '你好',
  session: 'default'
}));
```

## 人话版原理

**想象你在开一家「通讯公司」：**

| 概念 | 比喻 |
|------|------|
| Gateway | 接线员 |
| WebSocket | 电话线（实时） |
| Agent | 客服（AI） |
| Session | 客户对话历史 |

**怎么运作？**
1. 客户打电话（WebSocket 连接）
2. 接线员把话传给客服（Agent）
3. 客服回复
4. 接线员把话传回客户

**Mini 版 vs OpenClaw**：

| 功能 | OpenClaw | Mini 版 |
|------|----------|---------|
| 代码量 | 万行 | 200行 |
| 通道 | 10+ | 1 (WebSocket) |
| 复杂度 | 高 | 低 |
| 适合 | 生产 | 学习/玩具 |

## 项目结构

```
mini-openclaw/
├── main.py      # 核心代码
├── README.md    # 本文件
└── venv/        # 虚拟环境（不提交）
```

## 扩展通道

继承 `Channel` 类即可添加新通道：

```python
class TelegramChannel(Channel):
    async def send(self, target: str, message: str):
        # 调用 Telegram API
        pass

# 使用
gateway.channel = TelegramChannel()
```

## License

MIT © kuuila