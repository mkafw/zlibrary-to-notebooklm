#!/usr/bin/env python3
"""
Z-Library 搜索模块 - 通过关键词搜索书籍
"""

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("❌ Playwright 未安装")
    print("请运行: pip install playwright")
    sys.exit(1)


@dataclass
class BookInfo:
    """书籍信息数据类"""
    title: str
    author: str
    year: str
    language: str
    file_type: str  # PDF, EPUB, etc.
    file_size: str
    book_url: str  # 书籍详情页URL


class ZLibrarySearcher:
    """Z-Library 搜索器"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".zlibrary"
        self.storage_state = self.config_dir / "storage_state.json"
    
    async def search_books(self, keyword: str, max_results: int = 10) -> List[BookInfo]:
        """
        搜索书籍
        
        Args:
            keyword: 搜索关键词
            max_results: 最大返回结果数
            
        Returns:
            BookInfo列表
        """
        if not self.storage_state.exists():
            raise Exception("未找到Z-Library登录会话，请先运行 login.py")
        
        books = []
        
        async with async_playwright() as p:
            # 启动浏览器（使用保存的会话）
            browser = await p.chromium.launch_persistent_context(
                user_data_dir=str(self.config_dir / "browser_profile"),
                headless=True,  # 搜索可以使用无头模式
                args=['--disable-blink-features=AutomationControlled']
            )
            
            page = browser.pages[0] if browser.pages else await browser.new_page()
            page.set_default_timeout(30000)
            
            try:
                # 访问Z-Library搜索页面
                search_url = f"https://zh.zlib.li/s/{keyword}?"
                print(f"🔍 搜索: {keyword}")
                
                await page.goto(search_url, wait_until='domcontentloaded', timeout=60000)
                await asyncio.sleep(3)
                
                # 检查是否需要登录
                page_content = await page.content()
                if "登录" in page_content and "logout" not in page_content.lower():
                    raise Exception("需要登录Z-Library，请先运行 login.py")
                
                # 解析搜索结果
                books = await self._parse_search_results(page, max_results)
                
                print(f"✅ 找到 {len(books)} 本书")
                
            except Exception as e:
                print(f"❌ 搜索失败: {e}")
                raise
            finally:
                await browser.close()
        
        return books
    
    async def _parse_search_results(self, page, max_results: int) -> List[BookInfo]:
        """解析搜索结果页面"""
        books = []
        
        # 尝试多种选择器来查找书籍卡片
        selectors = [
            'div[data-element-type="book-card"]',
            '.book-card',
            '.resItemBox',
            '[class*="book"]',
            'article',
            '.item'
        ]
        
        book_cards = []
        for selector in selectors:
            book_cards = await page.query_selector_all(selector)
            if book_cards:
                print(f"✅ 使用选择器: {selector}，找到 {len(book_cards)} 个结果")
                break
        
        if not book_cards:
            # 尝试从页面内容中解析
            print("⚠️ 未找到标准书籍卡片，尝试通用解析...")
            book_cards = await page.query_selector_all('a[href*="/book/"]')
            print(f"📚 找到 {len(book_cards)} 个书籍链接")
        
        # 解析每本书的信息
        for i, card in enumerate(book_cards[:max_results]):
            try:
                book_info = await self._extract_book_info(card)
                if book_info:
                    books.append(book_info)
            except Exception as e:
                print(f"⚠️ 解析第 {i+1} 本书失败: {e}")
                continue
        
        return books
    
    async def _extract_book_info(self, card) -> Optional[BookInfo]:
        """从卡片中提取书籍信息"""
        try:
            # 获取书籍链接
            link_element = await card.query_selector('a[href*="/book/"]')
            if not link_element:
                return None
            
            href = await link_element.get_attribute('href')
            if not href:
                return None
            
            # 构建完整URL
            if href.startswith('http'):
                book_url = href
            else:
                book_url = f"https://zh.zlib.li{href}"
            
            # 提取书名
            title = "未知书名"
            title_selectors = ['h3', '.title', '[class*="title"]', 'h2', 'h4']
            for selector in title_selectors:
                title_elem = await card.query_selector(selector)
                if title_elem:
                    title = await title_elem.inner_text()
                    if title:
                        break
            
            # 如果标题还是空的，尝试从链接文本获取
            if title == "未知书名":
                title = await link_element.inner_text() or "未知书名"
            
            # 清理标题
            title = title.strip()[:100]  # 限制长度
            
            # 提取作者
            author = "未知作者"
            author_selectors = ['.author', '[class*="author"]', '[class*="authors"]', 'div:has-text("作者")']
            for selector in author_selectors:
                author_elem = await card.query_selector(selector)
                if author_elem:
                    author_text = await author_elem.inner_text()
                    if author_text:
                        author = author_text.strip()[:50]
                        break
            
            # 提取年份
            year = ""
            year_match = await card.query_selector('text=/\\d{4}/')
            if year_match:
                year = await year_match.inner_text() or ""
                year = year.strip()
            
            # 提取语言和格式
            language = ""
            file_type = "PDF"  # 默认
            file_size = ""
            
            # 尝试从文本中提取格式信息
            card_text = await card.inner_text()
            
            # 检测文件类型
            if 'pdf' in card_text.lower():
                file_type = "PDF"
            elif 'epub' in card_text.lower():
                file_type = "EPUB"
            elif 'mobi' in card_text.lower():
                file_type = "MOBI"
            
            # 检测文件大小 (匹配类似 "2.5 MB" 或 "1024 KB")
            import re
            size_match = re.search(r'(\d+\.?\d*)\s*(MB|KB|GB)', card_text, re.IGNORECASE)
            if size_match:
                file_size = size_match.group(0)
            
            return BookInfo(
                title=title,
                author=author,
                year=year,
                language=language,
                file_type=file_type,
                file_size=file_size,
                book_url=book_url
            )
            
        except Exception as e:
            print(f"⚠️ 提取书籍信息失败: {e}")
            return None


async def test_search():
    """测试搜索功能"""
    searcher = ZLibrarySearcher()
    
    # 测试关键词
    test_keyword = "Python"
    
    print("=" * 70)
    print(f"🧪 测试搜索: '{test_keyword}'")
    print("=" * 70)
    
    try:
        books = await searcher.search_books(test_keyword, max_results=5)
        
        print(f"\n📚 搜索结果 ({len(books)} 本):")
        print("-" * 70)
        
        for i, book in enumerate(books, 1):
            print(f"\n{i}. {book.title}")
            print(f"   作者: {book.author}")
            print(f"   年份: {book.year}")
            print(f"   格式: {book.file_type}")
            print(f"   大小: {book.file_size}")
            print(f"   链接: {book.book_url}")
        
        print("\n" + "=" * 70)
        print("✅ 测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_search())
