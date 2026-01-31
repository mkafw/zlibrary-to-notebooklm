#!/usr/bin/env python3
"""
Railway部署健康检查 - 防止休眠
"""

import asyncio
import logging
from telegram import Bot
from config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def keep_alive():
    """定期发送请求防止Railway休眠"""
    bot = Bot(token=config.bot_token)

    while True:
        try:
            # 获取Bot信息（轻量级请求）
            me = await bot.get_me()
            logger.info(f"✅ Keep-alive ping: Bot {me.username} is running")
        except Exception as e:
            logger.error(f"❌ Keep-alive failed: {e}")

        # 每10分钟ping一次
        await asyncio.sleep(600)


if __name__ == "__main__":
    if not config.validate():
        exit(1)

    logger.info("🚀 Starting Railway keep-alive service")
    asyncio.run(keep_alive())
