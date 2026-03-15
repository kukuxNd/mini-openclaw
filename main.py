#!/usr/bin/env python3
"""
Mini-OpenClaw - 最小化多通道 AI 网关
只有 ~200 行代码的精简版
"""
import asyncio
import json
import os
import uuid
from flask import Flask, request, jsonify
from websockets import serve, WebSocketServerProtocol
import http.client

# ==================== 配置 ====================
HOST = os.environ.get('HOST', '0.0.0.0')
PORT = int(os.environ.get('PORT', 18799))
WS_PORT = int(os.environ.get('WS_PORT', 18800))

app = Flask(__name__)

# ==================== 状态 ====================
clients = set()  # WebSocket 客户端
sessions = {}    # 会话存储

# ==================== 核心类 ====================
class Agent:
    """简单的 Agent（可以替换为真实 LLM API）"""
    
    def __init__(self, model: str = "mock"):
        self.model = model
    
    async def chat(self, message: str, context: dict = None) -> str:
        """模拟回复（实际可接入 OpenAI/Claude 等）"""
        # 这里可以替换为真实 LLM 调用
        responses = {
            "hello": "你好！我是 Mini-OpenClaw 🦞",
            "who": "我是虾3x 的小兄弟 mini 版",
            "help": "支持命令：/help /status /echo",
        }
        msg_lower = message.lower()
        for key, resp in responses.items():
            if key in msg_lower:
                return resp
        return f"收到：{message} (Mock 模式)"

# ==================== 消息通道 ====================
class Channel:
    """消息通道基类"""
    
    async def send(self, target: str, message: str):
        raise NotImplementedError

class WebChannel(Channel):
    """WebSocket 通道"""
    
    async def send(self, target: str, message: str):
        """发送消息给客户端"""
        msg = json.dumps({
            "type": "message",
            "id": str(uuid.uuid4())[:8],
            "text": message,
            "timestamp": str(uuid.uuid4())
        })
        # 广播给所有客户端
        if clients:
            await asyncio.gather(*[c.send(msg) for c in clients], return_exceptions=True)

# ==================== 网关核心 ====================
class Gateway:
    """消息网关"""
    
    def __init__(self):
        self.agent = Agent()
        self.channel = WebChannel()
        self.running = True
    
    async def handle_message(self, text: str, session_id: str = None) -> str:
        """处理消息"""
        # 创建会话
        if session_id not in sessions:
            sessions[session_id] = {"history": []}
        
        # 保存历史
        sessions[session_id]["history"].append({"role": "user", "content": text})
        
        # 调用 Agent
        response = await self.agent.chat(text, sessions[session_id])
        
        # 保存回复
        sessions[session_id]["history"].append({"role": "assistant", "content": response})
        
        return response
    
    async def broadcast(self, message: str):
        """广播消息"""
        await self.channel.send("all", message)

gateway = Gateway()

# ==================== Web API ====================
@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "ok",
        "clients": len(clients),
        "sessions": len(sessions)
    })

@app.route('/send', methods=['POST'])
def send_message():
    """发送消息给所有客户端"""
    data = request.json
    message = data.get('message', '')
    asyncio.create_task(gateway.broadcast(message))
    return jsonify({"status": "ok"})

@app.route('/sessions', methods=['GET'])
def list_sessions():
    """列出所有会话"""
    return jsonify({
        "sessions": [
            {"id": k, "messages": len(v["history"])}
            for k, v in sessions.items()
        ]
    })

# ==================== WebSocket 处理 ====================
async def ws_handler(websocket: WebSocketServerProtocol):
    """WebSocket 消息处理"""
    clients.add(websocket)
    print(f"🔌 Client connected ({len(clients)} total)")
    
    try:
        # 发送欢迎消息
        await websocket.send(json.dumps({
            "type": "welcome",
            "message": "🦞 Mini-OpenClaw 连接成功！"
        }))
        
        # 消息循环
        async for msg in websocket:
            try:
                data = json.loads(msg)
                msg_type = data.get("type")
                text = data.get("text", "")
                session_id = data.get("session", "default")
                
                if msg_type == "message":
                    # 处理消息
                    response = await gateway.handle_message(text, session_id)
                    
                    # 发送回复
                    await websocket.send(json.dumps({
                        "type": "reply",
                        "text": response,
                        "session": session_id
                    }))
                    
                    # 广播给其他客户端
                    for client in clients:
                        if client != websocket:
                            await client.send(json.dumps({
                                "type": "broadcast",
                                "text": f"[{session_id}] {text}",
                                "reply": response
                            }))
                            
            except json.JSONDecodeError:
                await websocket.send(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON"
                }))
                
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        clients.remove(websocket)
        print(f"🔌 Client disconnected ({len(clients)} remaining)")

# ==================== 主程序 ====================
async def main():
    print(f"""
🦞 Mini-OpenClaw v0.1.0

HTTP API:  http://{HOST}:{PORT}
WebSocket: ws://{HOST}:{WS_PORT}

Endpoints:
  GET  /health     - 健康检查
  POST /send       - 广播消息
  GET  /sessions   - 会话列表
  WS   /           - WebSocket 消息

使用示例:
  curl -X POST http://localhost:{PORT}/send -H "Content-Type: application/json" -d '{{"message":"hello"}}'
""")
    
    # 启动 WebSocket 服务器
    async with serve(ws_handler, HOST, WS_PORT):
        # Flask 运行在另一个线程
        from threading import Thread
        flask_thread = Thread(
            target=lambda: app.run(host=HOST, port=PORT, debug=False, use_reloader=False),
            daemon=True
        )
        flask_thread.start()
        
        # 保持运行
        await asyncio.Event().wait()

if __name__ == '__main__':
    asyncio.run(main())