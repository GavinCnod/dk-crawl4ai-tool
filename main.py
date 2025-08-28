#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度网页爬取工具
功能：爬取指定网页，并对"产品中心"下的链接进行深度爬取
作者：AI助手
"""

import asyncio
import os
import re
import aiohttp
import aiofiles
from urllib.parse import urljoin, urlparse
from typing import Set, List, Dict
from pathlib import Path
from crawl4ai import AsyncWebCrawler

class DeepWebCrawler:
    """
    深度网页爬取器类
    实现多层链接爬取、去重和文件保存功能
    """
    
    def __init__(self, max_depth: int = 5):
        """
        初始化爬取器
        
        Args:
            max_depth: 最大爬取深度
        """
        self.max_depth = max_depth
        self.crawled_urls: Set[str] = set()  # 已爬取的URL集合，用于去重
        self.url_queue: List[Dict] = []  # 待爬取的URL队列
        self.saved_files = 0  # 已保存的文件数量
        self.downloaded_images = 0  # 已下载的图片数量
        
    def clean_filename(self, title: str) -> str:
        """
        清理文件名中的非法字符
        
        Args:
            title: 原始标题
            
        Returns:
            清理后的安全文件名
        """
        if not title or title.strip() == '':
            return 'untitled'
        
        # 清理非法文件名字符
        safe_title = re.sub(r'[<>:"/\\|?*]', '_', title.strip())
        # 限制文件名长度
        if len(safe_title) > 100:
            safe_title = safe_title[:100]
        
        return safe_title
    
    def extract_product_links(self, markdown_content: str, base_url: str) -> List[str]:
        """
        从markdown内容中提取产品相关部分下的链接
        支持多种产品关键词和灵活的标题级别匹配
        
        Args:
            markdown_content: markdown格式的网页内容
            base_url: 基础URL，用于构建完整链接
            
        Returns:
            提取到的链接列表
        """
        links = []
        lines = markdown_content.split('\n')
        
        # 定义产品相关的关键词（中英文）
        product_keywords = [
            '产品中心', '产品', '产品列表', '产品分类',
            'products', 'product', 'product list', 'product center',
            'categories', 'category', 'catalogue', 'catalog'
        ]
        
        # 查找产品相关标题
        product_section_found = False
        current_level = 0
        
        product_section_content = []
        
        for line in lines:
            # 检查是否是标题行
            if line.strip().startswith('#'):
                line_text = line.strip()
                title_text = line_text.lstrip('#').strip()
                
                # 检查是否包含产品关键词
                is_product_section = any(keyword.lower() in title_text.lower() for keyword in product_keywords)
                
                if is_product_section:
                    product_section_found = True
                    current_level = len(line.strip()) - len(line.strip().lstrip('#'))
                    print(f"找到产品相关部分: {line.strip()}")
                    continue
                elif product_section_found:
                    # 如果遇到同级或更高级的标题，停止收集内容
                    line_level = len(line.strip()) - len(line.strip().lstrip('#'))
                    if line_level <= current_level:
                        break
            
            # 如果找到了产品部分，收集该部分的所有内容
            if product_section_found:
                product_section_content.append(line)
        
        # 处理收集到的产品部分内容
        if product_section_content:
            # 将所有内容合并为一个字符串
            full_content = '\n'.join(product_section_content)
            
            # 先移除图片标签 ![img](...)，但保留其他内容
            content_without_images = re.sub(r'!\[img\]\([^\)]+\)', '', full_content)
            
            # 处理多行链接格式，使用DOTALL标志匹配换行符
            link_pattern = r'\[([^\]]+?)\]\(([^\)]+?)\)'
            matches = re.findall(link_pattern, content_without_images, re.DOTALL)
            
            for text, url in matches:
                # 清理文本，移除多余的空白和换行符
                clean_text = re.sub(r'\s+', ' ', text.strip())
                
                # 跳过空的或无效的链接文本
                if not clean_text or clean_text in ['', 'img']:
                    continue
                
                # 跳过图片文件链接
                if url.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp')):
                    continue
                
                # 构建完整URL
                full_url = urljoin(base_url, url)
                if full_url not in links:
                    links.append(full_url)
                    print(f"提取到产品链接: {clean_text} -> {full_url}")
        
        return links
    
    async def download_image(self, session: aiohttp.ClientSession, img_url: str, folder_path: Path) -> str:
        """
        下载图片到指定文件夹
        
        Args:
            session: aiohttp会话
            img_url: 图片URL
            folder_path: 保存文件夹路径
            
        Returns:
            本地图片文件名，如果下载失败返回原URL
        """
        try:
            # 获取图片文件名
            parsed_url = urlparse(img_url)
            img_name = os.path.basename(parsed_url.path)
            
            # 如果没有扩展名，根据URL猜测
            if not img_name or '.' not in img_name:
                if 'jpg' in img_url.lower() or 'jpeg' in img_url.lower():
                    img_name = f"image_{hash(img_url) % 10000}.jpg"
                elif 'png' in img_url.lower():
                    img_name = f"image_{hash(img_url) % 10000}.png"
                else:
                    img_name = f"image_{hash(img_url) % 10000}.jpg"
            
            img_path = folder_path / img_name
            
            # 下载图片
            async with session.get(img_url) as response:
                if response.status == 200:
                    async with aiofiles.open(img_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            await f.write(chunk)
                    
                    print(f"    📷 图片已下载: {img_name}")
                    self.downloaded_images += 1
                    return img_name
                else:
                    print(f"    ✗ 图片下载失败 {img_url}: HTTP {response.status}")
                    return img_url
                    
        except Exception as e:
            print(f"    ✗ 图片下载出错 {img_url}: {e}")
            return img_url
    
    async def process_images_in_content(self, content: str, base_url: str, folder_path: Path) -> str:
        """
        处理markdown内容中的图片，下载并更新链接
        
        Args:
            content: markdown内容
            base_url: 基础URL
            folder_path: 保存文件夹路径
            
        Returns:
            处理后的markdown内容
        """
        # 查找所有图片链接
        img_pattern = r'!\[([^\]]*)\]\(([^\)]+)\)'
        img_matches = re.findall(img_pattern, content)
        
        if not img_matches:
            return content
        
        print(f"    🖼️  找到 {len(img_matches)} 个图片")
        
        async with aiohttp.ClientSession() as session:
            updated_content = content
            
            for alt_text, img_url in img_matches:
                # 构建完整的图片URL
                full_img_url = urljoin(base_url, img_url)
                
                # 检查是否为支持的图片格式
                if any(ext in full_img_url.lower() for ext in ['.jpg', '.jpeg', '.png']):
                    # 下载图片
                    local_img_name = await self.download_image(session, full_img_url, folder_path)
                    
                    # 如果下载成功，更新markdown中的链接
                    if local_img_name != full_img_url:
                        old_img_link = f"![{alt_text}]({img_url})"
                        new_img_link = f"![{alt_text}]({local_img_name})"
                        updated_content = updated_content.replace(old_img_link, new_img_link)
        
        return updated_content
    
    async def save_page_content(self, url: str, content: str, title: str):
        """
        保存页面内容到downloads文件夹下的独立文件夹中的markdown文件
        
        Args:
            url: 页面URL
            content: 页面内容
            title: 页面标题
        """
        # 创建downloads根目录
        downloads_dir = Path("downloads")
        downloads_dir.mkdir(exist_ok=True)
        
        # 创建文件夹名称
        folder_name = self.clean_filename(title)
        
        # 如果文件夹已存在，添加序号
        counter = 1
        original_folder_name = folder_name
        folder_path = downloads_dir / folder_name
        while folder_path.exists():
            folder_name = f"{original_folder_name}_{counter}"
            folder_path = downloads_dir / folder_name
            counter += 1
        
        # 创建文件夹
        folder_path.mkdir(exist_ok=True)
        
        try:
            # 处理图片下载和链接更新
            processed_content = await self.process_images_in_content(content, url, folder_path)
            
            # 保存markdown文件
            md_file_path = folder_path / "content.md"
            
            async with aiofiles.open(md_file_path, 'w', encoding='utf-8') as f:
                await f.write(f"# {title}\n\n")
                await f.write(f"**来源URL:** {url}\n\n")
                await f.write("---\n\n")
                await f.write(processed_content)
            
            print(f"✓ 内容已保存到文件夹: downloads/{folder_name}/content.md")
            self.saved_files += 1
        except Exception as e:
            print(f"✗ 保存文件失败 downloads/{folder_name}: {e}")
    
    async def crawl_page(self, crawler: AsyncWebCrawler, url: str, depth: int = 0):
        """
        爬取单个页面
        
        Args:
            crawler: 爬取器实例
            url: 要爬取的URL
            depth: 当前爬取深度
        """
        if url in self.crawled_urls or depth > self.max_depth:
            return
        
        try:
            print(f"{'  ' * depth}🔍 正在爬取 (深度 {depth}): {url}")
            
            result = await crawler.arun(url=url)
            
            if not result.success:
                print(f"{'  ' * depth}✗ 爬取失败: {url}")
                return
            
            self.crawled_urls.add(url)
            
            # 获取页面标题
            title = result.metadata.get('title', 'untitled')
            
            # 保存页面内容
            await self.save_page_content(url, result.markdown, title)
            
            # 如果还没达到最大深度，提取并爬取子链接
            if depth < self.max_depth:
                if depth == 0:
                    # 第一层：提取产品中心的链接
                    product_links = self.extract_product_links(result.markdown, url)
                    print(f"{'  ' * depth}📋 找到 {len(product_links)} 个产品链接")
                    
                    for link in product_links:
                        if link not in self.crawled_urls:
                            await self.crawl_page(crawler, link, depth + 1)
                else:
                    # 后续层：提取所有链接（可以根据需要调整策略）
                    all_links = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', result.markdown)
                    valid_links = []
                    
                    for text, link_url in all_links:
                        full_url = urljoin(url, link_url)
                        # 过滤掉外部链接和特殊链接
                        if (urlparse(full_url).netloc == urlparse(url).netloc and 
                            not full_url.startswith('mailto:') and 
                            not full_url.startswith('tel:') and
                            full_url not in self.crawled_urls):
                            valid_links.append(full_url)
                    
                    # 限制每层爬取的链接数量，避免过度爬取
                    limited_links = valid_links[:20]  # 最多爬取10个链接
                    
                    if limited_links:
                        print(f"{'  ' * depth}📋 找到 {len(limited_links)} 个有效链接")
                        
                        for link in limited_links:
                            await self.crawl_page(crawler, link, depth + 1)
            
        except Exception as e:
            print(f"{'  ' * depth}✗ 爬取出错 {url}: {e}")
    
    async def start_crawling(self, start_url: str):
        """
        开始深度爬取
        
        Args:
            start_url: 起始URL
        """
        print(f"🚀 开始深度爬取，最大深度: {self.max_depth}")
        print(f"📍 起始URL: {start_url}")
        print("=" * 60)
        
        async with AsyncWebCrawler(verbose=True) as crawler:
            await self.crawl_page(crawler, start_url, 0)
        
        print("=" * 60)
        print(f"✅ 爬取完成！共爬取了 {len(self.crawled_urls)} 个页面")
        print(f"📁 所有文件已保存到当前目录")

async def main():
    """
    主函数：启动深度网页爬取
    """
    print("=" * 60)
    print("DK自用工具 - 产品数据提取工具")
    print("=" * 60)
    
    # 获取用户输入的URL（必填）
    while True:
        start_url = input("请输入要爬取的起始URL（必填）: ").strip()
        if start_url:
            # 简单验证URL格式
            if not start_url.startswith(('http://', 'https://')):
                print("❌ 请输入有效的URL（以http://或https://开头）")
                continue
            break
        else:
            print("❌ URL不能为空，请重新输入")
    
    # 获取用户输入的最大深度（可选，默认为4）
    while True:
        depth_input = input("请输入最大爬取深度（默认为4，按回车使用默认值）: ").strip()
        if not depth_input:
            max_depth = 4
            break
        try:
            max_depth = int(depth_input)
            if max_depth < 1:
                print("❌ 深度必须大于0，请重新输入")
                continue
            if max_depth > 10:
                print("⚠️  深度过大可能导致爬取时间过长，建议不超过10层")
                confirm = input("是否继续？(y/n): ").strip().lower()
                if confirm not in ['y', 'yes', '是']:
                    continue
            break
        except ValueError:
            print("❌ 请输入有效的数字")
    
    # 创建深度爬取器实例
    deep_crawler = DeepWebCrawler(max_depth=max_depth)
    
    print("\n" + "=" * 60)
    print(f"🚀 开始深度爬取: {start_url}")
    print(f"📊 最大深度: {deep_crawler.max_depth}")
    print(f"📁 保存目录: downloads/")
    print("=" * 60)
    
    # 开始爬取
    await deep_crawler.start_crawling(start_url)
     
    print("\n" + "=" * 60)
    print("🎉 爬取完成！")
    print(f"📄 共爬取了 {len(deep_crawler.crawled_urls)} 个页面")
    print(f"💾 保存了 {deep_crawler.saved_files} 个文件")
    print(f"🖼️  下载了 {deep_crawler.downloaded_images} 张图片")
    print(f"📁 所有文件保存在 downloads/ 目录下")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())