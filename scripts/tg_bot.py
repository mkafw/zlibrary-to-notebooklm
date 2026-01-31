#!/usr/bin/env python3
"""
Telegram Bot 主程序 - Z-Library to NotebookLM
"""

import asyncio
import logging
import sys
from pathlib import Path

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    ConversationHandler
)

from config import config
from search import ZLibrarySearcher, BookInfo
from upload import ZLibraryAutoUploader

# 配置日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 会话状态
SEARCHING, SELECTING, DOWNLOADING = range(3)

# 存储用户搜索缓存
user_search_cache = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/start 命令 - 欢迎信息"""
    user = update.effective_user
    
    # 检查用户权限
    if not config.is_user_allowed(user.id):
        await update.message.reply_text(
            "❌ 你没有权限使用此 Bot。\n"
            "请联系管理员获取访问权限。"
        )
        return
    
    welcome_text = f"""
👋 你好 {user.first_name}!

📚 **Z-Library to NotebookLM Bot**

我可以帮你：
🔍 搜索 Z-Library 书籍
📥 自动下载
☁️ 上传到 NotebookLM

**使用方法：**
1️⃣ 发送 `/search 关键词` 搜索书籍
2️⃣ 从结果列表中选择书籍
3️⃣ 等待自动处理完成
4️⃣ 获得 NotebookLM 链接

**示例：**
`/search Python编程`
`/search 三体`
`/search 认知觉醒`

🚀 开始搜索吧！
"""
    
    await update.message.reply_text(welcome_text, parse_mode='Markdown')


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """/search 命令 - 搜索书籍"""
    user = update.effective_user
    
    # 检查用户权限
    if not config.is_user_allowed(user.id):
        await update.message.reply_text("❌ 你没有权限使用此 Bot。")
        return ConversationHandler.END
    
    # 获取搜索关键词
    if not context.args:
        await update.message.reply_text(
            "⚠️ 请提供搜索关键词\n"
            "示例: `/search Python编程`",
            parse_mode='Markdown'
        )
        return ConversationHandler.END
    
    keyword = ' '.join(context.args)
    
    # 发送搜索中消息
    searching_msg = await update.message.reply_text(
        f"🔍 正在搜索: **{keyword}**\n请稍候...",
        parse_mode='Markdown'
    )
    
    try:
        # 执行搜索
        searcher = ZLibrarySearcher()
        books = await searcher.search_books(keyword, max_results=10)
        
        if not books:
            await searching_msg.edit_text(
                f"❌ 未找到与 **{keyword}** 相关的书籍\n"
                f"请尝试其他关键词",
                parse_mode='Markdown'
            )
            return ConversationHandler.END
        
        # 缓存搜索结果
        user_search_cache[user.id] = {
            'keyword': keyword,
            'books': books,
            'message_id': searching_msg.message_id
        }
        
        # 构建书籍列表按钮
        keyboard = []
        for i, book in enumerate(books, 1):
            button_text = f"{i}. {book.title[:30]}... ({book.file_type})"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"book_{i}")])
        
        # 添加取消按钮
        keyboard.append([InlineKeyboardButton("❌ 取消", callback_data="cancel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # 构建搜索结果文本
        results_text = f"✅ 找到 **{len(books)}** 本相关书籍\n\n"
        results_text += f"搜索关键词: **{keyword}**\n\n"
        results_text += "请点击选择要下载的书籍："
        
        await searching_msg.edit_text(
            results_text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
        return SELECTING
        
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        await searching_msg.edit_text(
            f"❌ 搜索失败\n"
            f"错误: {str(e)}\n\n"
            f"请确保:\n"
            f"1. 已运行 `python3 scripts/login.py` 登录 Z-Library\n"
            f"2. Z-Library 可以正常访问"
        )
        return ConversationHandler.END


async def book_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """处理用户选择书籍"""
    query = update.callback_query
    user = update.effective_user
    
    await query.answer()
    
    if query.data == "cancel":
        await query.edit_message_text("❌ 已取消操作")
        return ConversationHandler.END
    
    # 获取选择的书籍索引
    try:
        book_index = int(query.data.split('_')[1]) - 1
    except (IndexError, ValueError):
        await query.edit_message_text("❌ 无效的选择")
        return ConversationHandler.END
    
    # 从缓存获取搜索结果
    cache = user_search_cache.get(user.id)
    if not cache or book_index >= len(cache['books']):
        await query.edit_message_text("❌ 搜索缓存已过期，请重新搜索")
        return ConversationHandler.END
    
    selected_book = cache['books'][book_index]
    
    # 显示选择的确认信息
    confirm_text = f"""
📖 已选择书籍:

**{selected_book.title}**
👤 作者: {selected_book.author}
📅 年份: {selected_book.year}
📄 格式: {selected_book.file_type}
💾 大小: {selected_book.file_size}

⬇️ 开始下载并上传到 NotebookLM...
"""
    
    await query.edit_message_text(confirm_text, parse_mode='Markdown')
    
    # 开始下载和上传流程
    try:
        await process_book_download(update, context, selected_book, user.id)
    except Exception as e:
        logger.error(f"处理失败: {e}")
        await query.edit_message_text(
            f"❌ 处理失败\n错误: {str(e)}"
        )
    
    # 清理缓存
    user_search_cache.pop(user.id, None)
    
    return ConversationHandler.END


async def process_book_download(
    update: Update, 
    context: ContextTypes.DEFAULT_TYPE, 
    book: BookInfo,
    user_id: int
) -> None:
    """处理书籍下载和上传"""
    query = update.callback_query
    
    # 更新状态为下载中
    await query.edit_message_text(
        f"📖 **{book.title}**\n\n"
        f"⬇️ 正在下载书籍...\n"
        f"这可能需要几分钟，请耐心等待",
        parse_mode='Markdown'
    )
    
    # 创建上传器并下载
    uploader = ZLibraryAutoUploader()
    
    try:
        # 下载书籍
        downloaded_file, file_format = await uploader.download_from_zlibrary(book.book_url)
        
        if not downloaded_file or not downloaded_file.exists():
            await query.edit_message_text(
                f"❌ 下载失败: {book.title}\n"
                f"无法下载该书籍，请尝试其他书籍"
            )
            return
        
        # 更新状态为上传中
        await query.edit_message_text(
            f"📖 **{book.title}**\n\n"
            f"✅ 下载完成\n"
            f"⬆️ 正在上传到 NotebookLM...",
            parse_mode='Markdown'
        )
        
        # 转换文件（如果需要）
        final_file = uploader.convert_to_txt(downloaded_file, file_format)
        
        # 上传到 NotebookLM
        result = uploader.upload_to_notebooklm(final_file)
        
        if result['success']:
            # 构建成功消息
            success_text = f"""
🎉 **处理完成！**

📚 **{result['title']}**

✅ 下载成功
✅ 已上传到 NotebookLM

🆔 **笔记本 ID:**
`{result['notebook_id']}`

🔗 **访问链接:**
https://notebooklm.google.com/notebook/{result['notebook_id']}

💡 **现在你可以在 NotebookLM 上问：**
• "这本书的核心观点是什么？"
• "总结主要章节内容"
• "作者有哪些独特见解？"
• "将内容整理成思维导图"
"""
            
            if 'chunks' in result:
                success_text += f"\n📦 文件已分割为 {result['chunks']} 个部分上传"
            
            await query.edit_message_text(success_text, parse_mode='Markdown')
            
        else:
            await query.edit_message_text(
                f"❌ 上传到 NotebookLM 失败\n"
                f"错误: {result.get('error', '未知错误')}\n\n"
                f"请检查:\n"
                f"1. NotebookLM CLI 是否已安装\n"
                f"2. 是否已运行 `notebooklm login`"
            )
            
    except Exception as e:
        logger.error(f"下载上传失败: {e}")
        await query.edit_message_text(
            f"❌ 处理过程中出错\n"
            f"错误: {str(e)}\n\n"
            f"可能原因:\n"
            f"• Z-Library 会话过期，请重新登录\n"
            f"• 网络连接问题\n"
            f"• 该书籍暂时无法下载"
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/help 命令 - 帮助信息"""
    help_text = f"""
📖 **使用帮助**

**命令列表：**
• `/start` - 开始使用，显示欢迎信息
• `/search <关键词>` - 搜索书籍
  示例: `/search Python编程`
• `/help` - 显示此帮助信息

**使用流程：**
1. 发送 `/search 书名或关键词`
2. 从搜索结果中选择书籍
3. 等待自动下载和上传
4. 获得 NotebookLM 链接

**注意事项：**
• 首次使用需要先登录 Z-Library
  运行: `python3 scripts/login.py`
• 同时需要先登录 NotebookLM
  运行: `notebooklm login`

**问题排查：**
如果搜索失败，请检查：
1. 是否已登录 Z-Library
2. Z-Library 网站是否可以访问
3. 网络连接是否正常
"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """取消当前操作"""
    user = update.effective_user
    user_search_cache.pop(user.id, None)
    
    await update.message.reply_text("❌ 操作已取消")
    return ConversationHandler.END


def main() -> None:
    """主函数 - 启动 Bot"""
    # 验证配置
    if not config.validate():
        print("❌ 配置验证失败，请检查 .env 文件")
        sys.exit(1)
    
    print("🚀 启动 Telegram Bot...")
    print(f"✅ Bot Token: {config.bot_token[:10]}...")
    print(f"📋 允许用户: {config.allowed_user_ids if config.allowed_user_ids else '所有用户'}")
    
    # 创建 Application
    application = Application.builder().token(config.bot_token).build()
    
    # 创建对话处理器
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("search", search_command)],
        states={
            SELECTING: [CallbackQueryHandler(book_selected, pattern="^(book_\\d+|cancel)$")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    # 添加命令处理器
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(conv_handler)
    
    # 启动 Bot
    print("🤖 Bot 已启动！按 Ctrl+C 停止")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
