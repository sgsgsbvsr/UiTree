#此檔案定義用於通訊之json欄位(後端送至前端)
from pydantic import BaseModel
from datetime import datetime, timezone
import zoneinfo

class ReadUIAndScreenshot(BaseModel):
    """告知APP讀取UI樹與截圖"""
    type: str
    sent_time: str

def now_timestamp() -> str:
    """回傳當下時間的函式，回傳型別為 str"""
    tz = zoneinfo.ZoneInfo("Asia/Taipei")
    return datetime.now(tz).isoformat()