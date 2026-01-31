#!/usr/bin/env python3
"""
自动清理管理器 - 针对低配服务器(512MB内存+1GB存储)
"""

import os
import glob
import shutil
import logging
from pathlib import Path
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class AutoCleanupManager:
    """自动清理管理器"""
    
    def __init__(self):
        self.downloads_dir = Path.home() / "Downloads"
        self.temp_dir = Path("/tmp")
        self.logs_dir = Path(__file__).parent.parent / "logs"
        
    def cleanup_after_upload(self, downloaded_file: Path = None):
        """
        上传完成后立即清理
        这是关键！释放所有临时文件
        """
        cleaned_size = 0
        
        # 1. 删除下载的书籍文件（如果提供）
        if downloaded_file and downloaded_file.exists():
            try:
                size = downloaded_file.stat().st_size
                downloaded_file.unlink()
                cleaned_size += size
                logger.info(f"🗑️  已删除: {downloaded_file.name} ({size/1024/1024:.1f}MB)")
            except Exception as e:
                logger.warning(f"⚠️  删除失败 {downloaded_file}: {e}")
        
        # 2. 清理所有PDF和EPUB（以防万一）
        for pattern in ["*.pdf", "*.epub", "*.mobi", "*.azw3"]:
            for file_path in self.downloads_dir.glob(pattern):
                try:
                    size = file_path.stat().st_size
                    file_path.unlink()
                    cleaned_size += size
                    logger.info(f"🗑️  已删除: {file_path.name} ({size/1024/1024:.1f}MB)")
                except:
                    pass
        
        # 3. 清理临时转换的Markdown文件
        for md_file in self.temp_dir.glob("*.md"):
            try:
                size = md_file.stat().st_size
                md_file.unlink()
                cleaned_size += size
                logger.info(f"🗑️  已删除临时文件: {md_file.name}")
            except:
                pass
        
        # 4. 清理分块文件（part1, part2等）
        for part_file in self.temp_dir.glob("*_part*.md"):
            try:
                part_file.unlink()
                logger.info(f"🗑️  已删除分块: {part_file.name}")
            except:
                pass
        
        # 5. 强制垃圾回收
        import gc
        gc.collect()
        
        if cleaned_size > 0:
            logger.info(f"✅ 共清理 {cleaned_size/1024/1024:.1f}MB 空间")
        
        return cleaned_size
    
    def cleanup_old_logs(self, days=3):
        """清理旧日志文件"""
        if not self.logs_dir.exists():
            return
            
        cutoff = datetime.now() - timedelta(days=days)
        cleaned = 0
        
        for log_file in self.logs_dir.glob("*.log"):
            try:
                mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
                if mtime < cutoff:
                    size = log_file.stat().st_size
                    log_file.unlink()
                    cleaned += size
                    logger.info(f"🗑️  已删除旧日志: {log_file.name}")
            except:
                pass
        
        if cleaned > 0:
            logger.info(f"✅ 共清理日志 {cleaned/1024/1024:.1f}MB")
    
    def emergency_cleanup(self):
        """紧急清理 - 当磁盘空间不足时调用"""
        logger.warning("🚨 执行紧急清理...")
        
        # 清理所有能清理的
        shutil.rmtree(self.downloads_dir, ignore_errors=True)
        self.downloads_dir.mkdir(exist_ok=True)
        
        # 清理/tmp
        for f in self.temp_dir.glob("*"):
            if f.is_file():
                f.unlink(missing_ok=True)
            elif f.is_dir():
                shutil.rmtree(f, ignore_errors=True)
        
        # 清理系统缓存（需要root）
        try:
            os.system("echo 3 > /proc/sys/vm/drop_caches")
        except:
            pass
        
        logger.info("🚨 紧急清理完成")
    
    def get_disk_usage(self):
        """获取磁盘使用情况"""
        stat = os.statvfs("/")
        total = stat.f_blocks * stat.f_frsize
        free = stat.f_bfree * stat.f_frsize
        used = total - free
        
        return {
            'total_mb': total / 1024 / 1024,
            'used_mb': used / 1024 / 1024,
            'free_mb': free / 1024 / 1024,
            'percent': (used / total) * 100
        }
    
    def check_and_cleanup(self, threshold=80):
        """
        检查磁盘空间，超过阈值则清理
        threshold: 磁盘使用百分比阈值
        """
        usage = self.get_disk_usage()
        
        logger.info(f"💾 磁盘使用: {usage['percent']:.1f}% "
                   f"({usage['used_mb']:.0f}MB / {usage['total_mb']:.0f}MB)")
        
        if usage['percent'] > threshold:
            logger.warning(f"⚠️  磁盘使用超过 {threshold}%，执行清理...")
            self.emergency_cleanup()
            
            # 再次检查
            usage = self.get_disk_usage()
            if usage['percent'] > threshold:
                logger.error(f"❌ 清理后磁盘仍不足 ({usage['percent']:.1f}%)，需要扩容！")
                return False
        
        return True


# 全局实例
cleanup_manager = AutoCleanupManager()


if __name__ == "__main__":
    # 测试
    print("🧹 测试自动清理功能")
    print("=" * 50)
    
    # 检查磁盘
    usage = cleanup_manager.get_disk_usage()
    print(f"当前磁盘使用: {usage['percent']:.1f}%")
    print(f"已用: {usage['used_mb']:.0f}MB")
    print(f"剩余: {usage['free_mb']:.0f}MB")
    
    print("\n🧹 执行清理...")
    cleanup_manager.cleanup_after_upload()
    cleanup_manager.cleanup_old_logs()
    
    # 再次检查
    usage = cleanup_manager.get_disk_usage()
    print(f"\n清理后磁盘使用: {usage['percent']:.1f}%")
    print(f"已用: {usage['used_mb']:.0f}MB")
    print(f"剩余: {usage['free_mb']:.0f}MB")
