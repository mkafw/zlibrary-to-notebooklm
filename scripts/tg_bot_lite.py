#!/usr/bin/env python3
"""
Telegram Bot 轻量版 - 带自动清理功能
针对低配服务器: 512MB内存 + 1GB存储
"""

import asyncio
import logging
import sys
import gc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    ConversationHandler,
)

from config import config
from search import ZLibrarySearcher, BookInfo
from auto_cleanup import cleanup_manager

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

SELECTING = range(1)
user_search_cache = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/start 命令"""
    user = update.effective_user

    if not config.is_user_allowed(user.id):
        await update.message.reply_text("❌ 你没有权限使用此 Bot。")
        return

    # 检查磁盘空间
    usage = cleanup_manager.get_disk_usage()
    disk_warning = ""
    if usage["percent"] > 80:
        disk_warning = f"\n⚠️ **注意**: 服务器存储空间紧张 ({usage['percent']:.0f}%)\n下载完成后会自动清理文件"

    welcome_text = f"""
👋 你好 {user.first_name}!

📚 **Z-Library to NotebookLM Bot**

💾 **服务器状态**: {usage["free_mb"]:.0f}MB 可用{disk_warning}

✨ **功能**:
• 搜索 Z-Library 书籍
• 自动下载并上传
• **下载后自动清理**（节省空间）

⚠️ **注意**:
• 处理速度较慢（低配服务器）
• 一次只能处理一个请求
• 每本书处理时间：5-10分钟

**使用方法：**
`/search 关键词`

**示例：**
`/search Python编程`
"""

    await update.message.reply_text(welcome_text, parse_mode="Markdown")


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """/search 命令"""
    user = update.effective_user

    if not config.is_user_allowed(user.id):
        await update.message.reply_text("❌ 你没有权限使用此 Bot。")
        return ConversationHandler.END

    # 检查磁盘空间
    if not cleanup_manager.check_and_cleanup(threshold=85):
        await update.message.reply_text(
            "❌ **服务器存储空间不足**\n\n"
            "磁盘使用率超过85%，无法处理新请求。\n"
            "请等待管理员清理空间或稍后再试。"
        )
        return ConversationHandler.END

    if not context.args:
        await update.message.reply_text(
            "⚠️ 请提供搜索关键词\n示例: `/search Python编程`", parse_mode="Markdown"
        )
        return ConversationHandler.END

    keyword = " ".join(context.args)

    searching_msg = await update.message.reply_text(
        f"🔍 正在搜索: **{keyword}**\n"
        f"💾 磁盘剩余: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB\n"
        f"⏳ 请耐心等待...",
        parse_mode="Markdown",
    )

    try:
        # 清理旧数据（释放内存）
        gc.collect()

        searcher = ZLibrarySearcher()
        books = await searcher.search_books(keyword, max_results=5)

        if not books:
            await searching_msg.edit_text(
                f"❌ 未找到与 **{keyword}** 相关的书籍", parse_mode="Markdown"
            )
            return ConversationHandler.END

        user_search_cache[user.id] = {
            "keyword": keyword,
            "books": books,
        }

        keyboard = []
        for i, book in enumerate(books, 1):
            button_text = f"{i}. {book.title[:25]}... ({book.file_type})"
            keyboard.append(
                [InlineKeyboardButton(button_text, callback_data=f"book_{i}")]
            )

        keyboard.append([InlineKeyboardButton("❌ 取消", callback_data="cancel")])
        reply_markup = InlineKeyboardMarkup(keyboard)

        results_text = f"✅ 找到 **{len(books)}** 本书\n\n"
        results_text += f"关键词: **{keyword}**\n"
        results_text += (
            f"可用空间: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB\n\n"
        )
        results_text += "请选择要下载的书籍："

        await searching_msg.edit_text(
            results_text, parse_mode="Markdown", reply_markup=reply_markup
        )

        return SELECTING

    except Exception as e:
        logger.error(f"搜索失败: {e}")
        await searching_msg.edit_text(f"❌ 搜索失败: {str(e)}")
        return ConversationHandler.END


async def book_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """处理书籍选择"""
    query = update.callback_query
    user = update.effective_user

    await query.answer()

    if query.data == "cancel":
        await query.edit_message_text("❌ 已取消")
        cleanup_manager.cleanup_after_upload()
        user_search_cache.pop(user.id, None)
        gc.collect()
        return ConversationHandler.END

    try:
        book_index = int(query.data.split("_")[1]) - 1
    except (IndexError, ValueError):
        await query.edit_message_text("❌ 无效选择")
        return ConversationHandler.END

    cache = user_search_cache.get(user.id)
    if not cache or book_index >= len(cache["books"]):
        await query.edit_message_text("❌ 缓存已过期")
        return ConversationHandler.END

    selected_book = cache["books"][book_index]

    # 检查磁盘空间是否足够（预估50MB）
    usage = cleanup_manager.get_disk_usage()
    if usage["free_mb"] < 100:
        await query.edit_message_text(
            "❌ **存储空间不足**\n\n"
            f"剩余空间: {usage['free_mb']:.0f}MB\n"
            f"需要至少: 100MB\n\n"
            "正在执行紧急清理..."
        )
        cleanup_manager.emergency_cleanup()

        # 再次检查
        usage = cleanup_manager.get_disk_usage()
        if usage["free_mb"] < 100:
            await query.edit_message_text(
                "❌ **清理后空间仍不足**\n\n请联系管理员扩容服务器"
            )
            return ConversationHandler.END

    await query.edit_message_text(
        f"📖 **{selected_book.title}**\n\n"
        f"💾 当前可用: {usage['free_mb']:.0f}MB\n"
        f"⬇️ 开始下载...\n\n"
        f"⏱️ 预计5-10分钟，请耐心等待\n"
        f"✅ 上传后会自动清理文件",
        parse_mode="Markdown",
    )

    try:
        await process_book_with_cleanup(update, context, selected_book, user.id)
    except Exception as e:
        logger.error(f"处理失败: {e}")
        await query.edit_message_text(f"❌ 处理失败: {str(e)}")

    # 最后清理
    user_search_cache.pop(user.id, None)
    gc.collect()

    return ConversationHandler.END


async def process_book_with_cleanup(
    update: Update, context: ContextTypes.DEFAULT_TYPE, book: BookInfo, user_id: int
) -> None:
    """处理书籍 - 带自动清理"""
    query = update.callback_query
    downloaded_file = None

    try:
        import subprocess
        import re

        # 直接调用upload.py（子进程，节省内存）
        cmd = f"cd {Path(__file__).parent.parent} && python3 scripts/upload.py '{book.book_url}'"

        await query.edit_message_text(
            f"📖 **{book.title}**\n\n"
            f"⬇️ 下载和上传中...\n"
            f"💾 磁盘: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB可用\n\n"
            f"⏱️ 大约需要5-10分钟\n"
            f"🧹 完成后自动清理",
            parse_mode="Markdown",
        )

        # 运行上传脚本
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=900,  # 15分钟超时
        )

        # 无论成功与否，立即清理
        cleaned_size = cleanup_manager.cleanup_after_upload()

        if result.returncode == 0:
            output = result.stdout

            # 解析notebook_id
            notebook_match = re.search(r"笔记本 ID:\s*([a-f0-9-]+)", output)

            if notebook_match:
                notebook_id = notebook_match.group(1)

                success_text = f"""
🎉 **处理完成！**

📚 **{book.title}**

✅ 下载成功
✅ 已上传到 NotebookLM
🧹 已清理临时文件 (+{cleaned_size / 1024 / 1024:.1f}MB)

🆔 **笔记本 ID:**
`{notebook_id}`

🔗 **访问链接:**
https://notebooklm.google.com/notebook/{notebook_id}

💡 **现在可以问：**
• "这本书的核心观点是什么？"
• "总结主要章节内容"
• "作者有哪些独特见解？"

💾 剩余空间: {cleanup_manager.get_disk_usage()["free_mb"]:.0f}MB
"""
                await query.edit_message_text(success_text, parse_mode="Markdown")
            else:
                await query.edit_message_text(
                    f"✅ 处理完成！\n\n"
                    f"📚 {book.title}\n"
                    f"🧹 已清理 {cleaned_size / 1024 / 1024:.1f}MB\n\n"
                    f"请检查NotebookLM查看结果"
                )
        else:
            # 上传失败也要清理
            error_msg = result.stderr if result.stderr else "未知错误"
            await query.edit_message_text(
                f"❌ 处理失败\n\n"
                f"错误: {error_msg[:200]}\n\n"
                f"🧹 已清理临时文件\n"
                f"💾 剩余空间: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB\n\n"
                f"可能原因：\n"
                f"• Z-Library登录过期\n"
                f"• 网络超时\n"
                f"• NotebookLM CLI未登录"
            )

    except subprocess.TimeoutExpired:
        # 超时也要清理
        cleanup_manager.cleanup_after_upload()
        await query.edit_message_text(
            f"⏱️ 处理超时（15分钟）\n\n"
            f"可能原因：\n"
            f"• 服务器配置太低\n"
            f"• 书籍文件太大\n"
            f"• 网络速度慢\n\n"
            f"🧹 已清理临时文件\n"
            f"💾 剩余空间: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB\n\n"
            f"建议：更换1GB+内存服务器"
        )
    except Exception as e:
        # 异常也要清理
        cleanup_manager.cleanup_after_upload()
        await query.edit_message_text(
            f"❌ 错误: {str(e)}\n\n"
            f"🧹 已清理临时文件\n"
            f"💾 剩余空间: {cleanup_manager.get_disk_usage()['free_mb']:.0f}MB"
        )


def main() -> None:
    """启动Bot"""
    if not config.validate():
        print("❌ 配置验证失败")
        sys.exit(1)

    # 启动时清理一次
    logger.info("🧹 启动时清理...")
    cleanup_manager.cleanup_after_upload()
    cleanup_manager.cleanup_old_logs()

    usage = cleanup_manager.get_disk_usage()
    logger.info(
        f"💾 当前磁盘: {usage['percent']:.1f}% 使用, {usage['free_mb']:.0f}MB 可用"
    )

    print("🚀 启动 Telegram Bot (自动清理版)")
    print(f"💾 磁盘: {usage['free_mb']:.0f}MB 可用")

    application = Application.builder().token(config.bot_token).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("search", search_command)],
        states={
            SELECTING: [
                CallbackQueryHandler(book_selected, pattern="^(book_\\d+|cancel)$")
            ],
        },
        fallbacks=[CommandHandler("start", start)],
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(conv_handler)

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
EOF
