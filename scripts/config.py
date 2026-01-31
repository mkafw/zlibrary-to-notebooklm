#!/usr/bin/env python3
"""
配置管理模块 - 加载环境变量和配置
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
def load_env():
    """加载 .env 文件"""
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        return True
    return False

# 配置类
class Config:
    """应用配置"""
    
    def __init__(self):
        # 尝试加载 .env 文件
        load_env()
        
        # Telegram Bot Token
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        
        # 允许访问的用户列表
        allowed_ids_str = os.getenv('ALLOWED_USER_IDS', '')
        self.allowed_user_ids = [
            int(uid.strip()) 
            for uid in allowed_ids_str.split(',') 
            if uid.strip()
        ] if allowed_ids_str else []
        
        # Z-Library 配置
        self.zlibrary_email = os.getenv('ZLIBRARY_EMAIL')
        self.zlibrary_password = os.getenv('ZLIBRARY_PASSWORD')
    
    def validate(self) -> bool:
        """验证必要配置是否完整"""
        if not self.bot_token:
            print("❌ 错误: TELEGRAM_BOT_TOKEN 未设置")
            print("💡 请从 @BotFather 获取 Bot Token")
            print("📝 复制 .env.example 为 .env 并填入配置")
            return False
        return True
    
    def is_user_allowed(self, user_id: int) -> bool:
        """检查用户是否有权限使用 Bot"""
        # 如果没有设置限制，允许所有用户
        if not self.allowed_user_ids:
            return True
        return user_id in self.allowed_user_ids

# 全局配置实例
config = Config()

if __name__ == "__main__":
    # 测试配置加载
    print("🔧 配置测试")
    print("=" * 50)
    
    if config.validate():
        print("✅ Bot Token: 已设置")
        print(f"📋 允许用户: {config.allowed_user_ids if config.allowed_user_ids else '所有用户'}")
        print("✅ 配置加载成功！")
    else:
        print("❌ 配置验证失败")
        exit(1)
