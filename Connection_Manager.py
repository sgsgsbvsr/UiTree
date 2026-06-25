import asyncio
from fastapi import WebSocket, FastAPI
from communication import  ReadUIAndScreenshot, now_timestamp
from pydantic import BaseModel


class ConnectionManager:     #全域的狀態共享中心，為"邏輯層"與"通訊層"的 通訊橋樑（Intermediary）
    def __init__(self):
        self.websocket: WebSocket | None = None
        self.is_active = True                       #控制連線狀態
        self.agent_started = False                  #防止重複啟動 Agent
        self._message_queue: asyncio.Queue[dict] = asyncio.Queue()    #使用訊息佇列

    async def send_read_messages(self):
        """告知APP讀取UI tree與截圖"""
        if self.websocket is None:
            raise RuntimeError("WebSocket 尚未連線")
        
        json_data = ReadUIAndScreenshot(
            type = "read_ui",
            sent_time = now_timestamp()
        )
        await self.websocket.send_json(
            json_data.model_dump(mode='json')
        )


    async def wait_for_user(self, expected_type: str) -> dict:
        """等待指定 type 的訊息，非預期的訊息會重新放回 queue 尾端"""
        while True:
            data: dict = await self._message_queue.get()
            if data.get("type") == expected_type:       #取出符合 type 值的訊息
                return data
            else:
                # 不是要的類型，放回去等下一個節點消費
                await self._message_queue.put(data)
                await asyncio.sleep(0.05)   # 避免 busy loop

    def handle_user_response(self, data: dict):
        """receive_loop 收到訊息後丟進 queue 訊息佇列"""
        self._message_queue.put_nowait(data)
    
    def disconnect(self):
        """主動標記連線結束"""
        self.is_active = False
        self.agent_started = False


manager = ConnectionManager()
