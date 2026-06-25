import asyncio
import base64
import sys
from Connection_Manager import manager

EXPECTED_RESPONSE_TYPE = "ui_screen_data"


def _get_key_nonblocking():
    """非阻塞讀取單一按鍵，沒有輸入時回傳 None"""
    if sys.platform.startswith("win"):
        import msvcrt
        if msvcrt.kbhit():
            ch = msvcrt.getch()
            try:
                return ch.decode("utf-8", errors="ignore").lower()
            except Exception:
                return None
        return None
    else:
        import select
        dr, _, _ = select.select([sys.stdin], [], [], 0)
        if dr:
            return sys.stdin.read(1).lower()
        return None


async def manual_control_loop():
    print("=== 手動控制迴圈已啟動 ===")
    print("按 [S] 送出讀取 UI 指令並等待回應；按 [Q] 離開迴圈。")

    # 非 Windows 平台要把 terminal 設成 cbreak 模式，才能不按 Enter 就逐字讀取
    old_settings = None
    if not sys.platform.startswith("win"):
        import termios
        import tty
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        tty.setcbreak(fd)

    try:
        while True:
            key = _get_key_nonblocking()

            if key == "s":
                if manager.websocket is None:
                    print("[警告] WebSocket 尚未連線，無法送出指令。")
                else:
                    print("[送出] read_ui 指令...")
                    await manager.send_read_messages()
                    print("[等待] 等待 APP 回傳資料...")
                    try:
                        response = await manager.wait_for_user(EXPECTED_RESPONSE_TYPE)
                        print("[收到] APP 回傳內容：")

                        ui_tree = response.get("ui_tree")
                        screen_shot = response.get("screen_shot")

                        print("--- UI Tree ---")
                        print(ui_tree)

                        if screen_shot:
                            b64_clean = screen_shot.split(",")[-1]
                            image_bytes = base64.b64decode(b64_clean)
                            with open("manual_capture.jpg", "wb") as f:
                                f.write(image_bytes)
                            print("[已儲存] 截圖已存成 manual_capture.jpg")
                    except Exception as e:
                        print(f"[錯誤] 等待回應時發生例外：{e}")

            elif key == "q":
                print("=== 離開手動控制迴圈 ===")
                break

            await asyncio.sleep(0.05)  # 避免 busy loop 吃滿 CPU
    finally:
        if old_settings is not None:
            import termios
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)


if __name__ == "__main__":
    # 注意：單獨執行此檔案時 manager.websocket 一定是 None
    # （因為沒有任何 server 在跑，APP 連不進來）。
    # 這個 __main__ 區塊只是方便你先確認按鍵偵測邏輯是否正常。
    asyncio.run(manual_control_loop())