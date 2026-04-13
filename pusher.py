"""
pusher.py — 通过 Telegram Bot API 发送消息
"""
import logging
import os

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
_API_BASE = "https://api.telegram.org/bot{token}"

# Telegram 单条消息最大 4096 字符
_MAX_LEN = 4096


def _send_single(token: str, chat_id: str, text: str) -> None:
    """发送一条消息（不超过 4096 字符）。"""
    url = f"{_API_BASE.format(token=token)}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()


def send_report(text: str, token: str = "", chat_id: str = "") -> bool:
    """
    推送日报文本到 Telegram。
    超过 4096 字符时自动拆分为多条消息。

    参数:
        text     — 待发送的文本
        token    — Bot Token（缺省读取环境变量 TELEGRAM_BOT_TOKEN）
        chat_id  — Chat ID（缺省读取环境变量 TELEGRAM_CHAT_ID）

    返回: 发送成功返回 True，否则返回 False
    """
    token = token or _TOKEN
    chat_id = chat_id or _CHAT_ID

    if not token or not chat_id:
        raise ValueError(
            "未设置 TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID，"
            "请在 .env 文件或环境变量中配置。"
        )

    # 按最大长度拆分
    chunks: list[str] = []
    while len(text) > _MAX_LEN:
        split_pos = text.rfind("\n", 0, _MAX_LEN)
        if split_pos == -1:
            split_pos = _MAX_LEN
        chunks.append(text[:split_pos])
        text = text[split_pos:].lstrip("\n")
    if text:
        chunks.append(text)

    try:
        for chunk in chunks:
            _send_single(token, chat_id, chunk)
        logger.info("消息推送成功（共 %d 条）", len(chunks))
        return True
    except requests.RequestException as exc:
        logger.error("消息推送失败: %s", exc)
        return False
