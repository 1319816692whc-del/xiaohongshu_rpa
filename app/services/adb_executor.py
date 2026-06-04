import asyncio
import random
import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


class ADBExecutor:
    def __init__(self):
        self._connections = {}

    def _get_device(self, phone_ip: str, adb_port: int = 5555):
        import uiautomator2 as u2
        addr = f"{phone_ip}:{adb_port}"
        if addr not in self._connections:
            try:
                self._connections[addr] = u2.connect(addr)
            except Exception as e:
                logger.error(f"ADB 连接失败 {addr}: {e}")
                raise
        return self._connections[addr]

    def connect(self, phone_ip: str, adb_port: int = 5555) -> bool:
        try:
            d = self._get_device(phone_ip, adb_port)
            info = d.info
            logger.info(f"ADB 连接成功 {phone_ip}:{adb_port}, 设备: {info.get('productName', 'unknown')}")
            return True
        except Exception as e:
            logger.error(f"ADB 连接测试失败 {phone_ip}:{adb_port}: {e}")
            return False

    def open_xhs(self, phone_ip: str, adb_port: int = 5555) -> bool:
        try:
            d = self._get_device(phone_ip, adb_port)
            d.app_start("com.xingin.xhs")
            time.sleep(3)
            return True
        except Exception as e:
            logger.error(f"打开小红书失败: {e}")
            return False

    def navigate_to_dm(self, phone_ip: str, adb_port: int = 5555) -> bool:
        try:
            d = self._get_device(phone_ip, adb_port)
            msg_tab = d(text="消息")
            if msg_tab.exists(timeout=5):
                msg_tab.click()
                time.sleep(2)
                return True
            logger.warning("未找到消息 Tab")
            return False
        except Exception as e:
            logger.error(f"导航到消息页失败: {e}")
            return False

    def open_chat(self, phone_ip: str, adb_port: int, target_name: str) -> bool:
        try:
            d = self._get_device(phone_ip, adb_port)
            target = d(textContains=target_name)
            if target.exists(timeout=5):
                target.click()
                time.sleep(2)
                return True
            logger.warning(f"未找到聊天对象: {target_name}")
            return False
        except Exception as e:
            logger.error(f"打开聊天失败: {e}")
            return False

    async def send_message(
        self,
        phone_ip: str,
        adb_port: int,
        target_name: str,
        content: str,
        typing_delay: float = 0.1,
        typing_random: float = 0.05,
        click_offset: int = 5,
    ) -> bool:
        try:
            d = self._get_device(phone_ip, adb_port)

            if not self.open_chat(phone_ip, adb_port, target_name):
                return False

            input_box = d(className="android.widget.EditText")
            if not input_box.exists(timeout=5):
                logger.warning("未找到输入框")
                return False

            input_box.click()
            time.sleep(0.5)

            for char in content:
                d.send_keys(char, clear=False)
                delay = typing_delay + random.uniform(0, typing_random)
                await asyncio.sleep(delay)

            send_btn = d(text="发送")
            if not send_btn.exists(timeout=3):
                send_btn = d(description="发送")
            if send_btn.exists(timeout=2):
                offset_x = random.randint(-click_offset, click_offset)
                offset_y = random.randint(-click_offset, click_offset)
                send_btn.click(offset_x, offset_y)
                logger.info(f"消息已发送到 {target_name}: {content[:30]}...")
                return True

            logger.warning("未找到发送按钮")
            return False
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return False

    def _extract_dm_item(self, item) -> dict:
        """从一个会话项中提取昵称、预览和未读数"""
        texts = item.child(className="android.widget.TextView")
        if texts.count < 2:
            return None
        name = texts[0].get_text()
        preview = texts[1].get_text()
        unread = 0
        for i in range(2, texts.count):
            txt = texts[i].get_text().strip()
            if txt.isdigit():
                unread = int(txt)
                break
        return {"name": name, "preview": preview, "unread": unread}

    def _extract_chat_text(self, msg) -> str:
        text = msg.get_text()
        return text.strip() if text and text.strip() else None

    def _scroll_and_collect(self, d, collect_fn, dedup_key_fn, max_scrolls=10, no_new_limit=3, scroll_direction="up", wait_sec=1.5):
        """
        通用滚动采集逻辑。
        collect_fn: 无参数，返回当前屏幕采集到的元素列表
        dedup_key_fn: 接收元素，返回用于去重的 key
        scroll_direction: "up"=内容下移(翻页), "down"=内容上移(查看更早消息)
        """
        seen_keys = set()
        all_items = []
        no_new_count = 0

        for _ in range(max_scrolls):
            current = collect_fn()
            new_in_view = 0
            for item in current:
                key = dedup_key_fn(item)
                if key and key not in seen_keys:
                    seen_keys.add(key)
                    all_items.append(item)
                    new_in_view += 1

            if new_in_view == 0:
                no_new_count += 1
                if no_new_count >= no_new_limit:
                    break
            else:
                no_new_count = 0

            d.swipe_ext(scroll_direction)
            time.sleep(wait_sec)

        return all_items

    def get_dm_list(self, phone_ip: str, adb_port: int = 5555) -> list:
        try:
            d = self._get_device(phone_ip, adb_port)
            items_container = d(className="androidx.recyclerview.widget.RecyclerView")

            def collect():
                items = items_container.child(className="android.widget.LinearLayout")
                result = []
                for item in items:
                    try:
                        dm = self._extract_dm_item(item)
                        if dm:
                            result.append(dm)
                    except Exception:
                        continue
                return result

            return self._scroll_and_collect(
                d, collect, dedup_key_fn=lambda x: x["name"],
                max_scrolls=10, no_new_limit=3, scroll_direction="up"
            )
        except Exception as e:
            logger.error(f"获取私信列表失败: {e}")
            return []

    def get_chat_messages(self, phone_ip: str, adb_port: int, target_name: str) -> list:
        try:
            d = self._get_device(phone_ip, adb_port)
            if not self.open_chat(phone_ip, adb_port, target_name):
                return []

            def collect():
                messages = d(className="android.widget.TextView")
                result = []
                for msg in messages:
                    text = self._extract_chat_text(msg)
                    if text:
                        result.append({"content": text, "sender": "unknown"})
                return result

            return self._scroll_and_collect(
                d, collect, dedup_key_fn=lambda x: x["content"],
                max_scrolls=15, no_new_limit=3, scroll_direction="down"
            )
        except Exception as e:
            logger.error(f"获取聊天记录失败: {e}")
            return []

    def close(self, phone_ip: str, adb_port: int = 5555):
        addr = f"{phone_ip}:{adb_port}"
        if addr in self._connections:
            del self._connections[addr]


adb_executor = ADBExecutor()
