#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据导出和集成模块
功能：支持多种格式的数据导出和第三方系统集成
作者：AI助手
"""

import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
import asyncio
import aiohttp
import sqlite3
from loguru import logger

# 导入第三方库
try:
    import pandas as pd
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.chart import BarChart, Reference
except ImportError:
    pd = None
    openpyxl = None

try:
    import pymongo
except ImportError:
    pymongo = None

try:
    import mysql.connector
except ImportError:
    mysql = None

@dataclass
class ExportConfig:
    """
    导出配置类
    """
    # 输出目录
    output_directory: str = "exports"
    
    # 文件命名
    filename_prefix: str = "competitor_data"
    include_timestamp: bool = True
    
    # 导出格式
    export_json: bool = True
    export_csv: bool = True
    export_excel: bool = True
    export_xml: bool = False
    export_sql: bool = False
    
    # Excel配置
    excel_include_charts: bool = True
    excel_auto_filter: bool = True
    excel_freeze_panes: bool = True
    
    # 数据过滤
    min_price: float = 0
    max_price: float = float('inf')
    include_empty_products: bool = False
    
    # 字段选择
    product_fields: List[str] = None
    seo_fields: List[str] = None
    
    def __post_init__(self):
        if self.product_fields is None:
            self.product_fields = [
                'name', 'price', 'brand', 'category', 'description', 
                'features', 'availability', 'rating', 'review_count'
            ]
        if self.seo_fields is None:
            self.seo_fields = [
                'title_tag', 'meta_description', 'seo_score', 'word_count',
                'internal_links_count', 'external_links_count', 'images_count'
            ]

@dataclass
class DatabaseConfig:
    """
    数据库配置类
    """
    # SQLite配置
    sqlite_file: str = "competitor_data.db"
    
    # MySQL配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = ""
    mysql_password: str = ""
    mysql_database: str = "competitor_analysis"
    
    # MongoDB配置
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "competitor_analysis"
    mongodb_collection: str = "analysis_results"

@dataclass
class APIConfig:
    """
    API集成配置类
    """
    # Webhook配置
    webhook_urls: List[str] = None
    webhook_headers: Dict[str, str] = None
    
    # Google Sheets配置
    google_sheets_enabled: bool = False
    google_sheets_id: str = ""
    google_service_account_file: str = ""
    
    # Slack配置
    slack_enabled: bool = False
    slack_webhook_url: str = ""
    slack_channel: str = "#competitor-analysis"
    
    # 企业微信配置
    wechat_work_enabled: bool = False
    wechat_work_webhook: str = ""
    
    def __post_init__(self):
        if self.webhook_urls is None:
            self.webhook_urls = []
        if self.webhook_headers is None:
            self.webhook_headers = {'Content-Type': 'application/json'}

class DataProcessor:
    """
    数据处理器
    """
    
    def __init__(self, config: ExportConfig):
        """
        初始化数据处理器
        
        Args:
            config: 导出配置
        """
        self.config = config
        self.logger = logger
    
    def filter_products(self, products: List[Dict]) -> List[Dict]:
        """
        过滤产品数据
        
        Args:
            products: 产品列表
            
        Returns:
            List[Dict]: 过滤后的产品列表
        """
        filtered = []
        
        for product in products:
            # 价格过滤
            price = product.get('price', 0)
            if price < self.config.min_price or price > self.config.max_price:
                continue
            
            # 空产品过滤
            if not self.config.include_empty_products:
                if not product.get('name') or product.get('name') == '未知':
                    continue
            
            # 字段过滤
            filtered_product = {}
            for field in self.config.product_fields:
                if field in product:
                    filtered_product[field] = product[field]
            
            filtered.append(filtered_product)
        
        return filtered
    
    def filter_seo_data(self, seo_data: Dict) -> Dict:
        """
        过滤SEO数据
        
        Args:
            seo_data: SEO数据
            
        Returns:
            Dict: 过滤后的SEO数据
        """
        filtered = {}
        
        for url, data in seo_data.items():
            filtered_data = {}
            for field in self.config.seo_fields:
                if field in data:
                    filtered_data[field] = data[field]
            
            if filtered_data:
                filtered[url] = filtered_data
        
        return filtered
    
    def prepare_export_data(self, analysis_results: Dict) -> Dict:
        """
        准备导出数据
        
        Args:
            analysis_results: 分析结果
            
        Returns:
            Dict: 准备好的导出数据
        """
        export_data = {
            'metadata': {
                'export_time': datetime.now().isoformat(),
                'total_products': len(analysis_results.get('products', [])),
                'total_pages': len(analysis_results.get('seo_metrics', {})),
                'crawl_summary': analysis_results.get('crawl_summary', {})
            },
            'products': self.filter_products(analysis_results.get('products', [])),
            'seo_metrics': self.filter_seo_data(analysis_results.get('seo_metrics', {})),
            'competitor_info': analysis_results.get('competitor_info', {})
        }
        
        return export_data

class FileExporter:
    """
    文件导出器
    """
    
    def __init__(self, config: ExportConfig):
        """
        初始化文件导出器
        
        Args:
            config: 导出配置
        """
        self.config = config
        self.output_dir = Path(config.output_directory)
        self.output_dir.mkdir(exist_ok=True)
        self.logger = logger
    
    def generate_filename(self, extension: str, suffix: str = "") -> str:
        """
        生成文件名
        
        Args:
            extension: 文件扩展名
            suffix: 文件名后缀
            
        Returns:
            str: 完整文件路径
        """
        filename = self.config.filename_prefix
        
        if suffix:
            filename += f"_{suffix}"
        
        if self.config.include_timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename += f"_{timestamp}"
        
        filename += f".{extension}"
        
        return str(self.output_dir / filename)
    
    def export_json(self, data: Dict, filename: str = None) -> str:
        """
        导出JSON格式
        
        Args:
            data: 要导出的数据
            filename: 文件名（可选）
            
        Returns:
            str: 导出文件路径
        """
        if filename is None:
            filename = self.generate_filename("json")
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            self.logger.info(f"JSON导出成功: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"JSON导出失败: {e}")
            raise
    
    def export_csv(self, data: Dict, filename: str = None) -> List[str]:
        """
        导出CSV格式
        
        Args:
            data: 要导出的数据
            filename: 文件名前缀（可选）
            
        Returns:
            List[str]: 导出文件路径列表
        """
        exported_files = []
        
        try:
            # 导出产品数据
            if data.get('products'):
                products_file = filename or self.generate_filename("csv", "products")
                
                with open(products_file, 'w', newline='', encoding='utf-8') as f:
                    if data['products']:
                        writer = csv.DictWriter(f, fieldnames=data['products'][0].keys())
                        writer.writeheader()
                        writer.writerows(data['products'])
                
                exported_files.append(products_file)
                self.logger.info(f"产品CSV导出成功: {products_file}")
            
            # 导出SEO数据
            if data.get('seo_metrics'):
                seo_file = self.generate_filename("csv", "seo")
                
                # 将SEO数据转换为表格格式
                seo_rows = []
                for url, metrics in data['seo_metrics'].items():
                    row = {'url': url}
                    row.update(metrics)
                    seo_rows.append(row)
                
                if seo_rows:
                    with open(seo_file, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=seo_rows[0].keys())
                        writer.writeheader()
                        writer.writerows(seo_rows)
                    
                    exported_files.append(seo_file)
                    self.logger.info(f"SEO CSV导出成功: {seo_file}")
            
            return exported_files
            
        except Exception as e:
            self.logger.error(f"CSV导出失败: {e}")
            raise
    
    def export_excel(self, data: Dict, filename: str = None) -> str:
        """
        导出Excel格式
        
        Args:
            data: 要导出的数据
            filename: 文件名（可选）
            
        Returns:
            str: 导出文件路径
        """
        if not pd or not openpyxl:
            raise ImportError("需要安装 pandas 和 openpyxl 库")
        
        if filename is None:
            filename = self.generate_filename("xlsx")
        
        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # 导出产品数据
                if data.get('products'):
                    products_df = pd.DataFrame(data['products'])
                    products_df.to_excel(writer, sheet_name='产品数据', index=False)
                
                # 导出SEO数据
                if data.get('seo_metrics'):
                    seo_rows = []
                    for url, metrics in data['seo_metrics'].items():
                        row = {'URL': url}
                        row.update(metrics)
                        seo_rows.append(row)
                    
                    if seo_rows:
                        seo_df = pd.DataFrame(seo_rows)
                        seo_df.to_excel(writer, sheet_name='SEO数据', index=False)
                
                # 导出汇总数据
                if data.get('metadata'):
                    summary_data = []
                    for key, value in data['metadata'].items():
                        summary_data.append({'指标': key, '值': str(value)})
                    
                    summary_df = pd.DataFrame(summary_data)
                    summary_df.to_excel(writer, sheet_name='汇总信息', index=False)
            
            # 美化Excel文件
            if self.config.excel_include_charts or self.config.excel_auto_filter:
                self._beautify_excel(filename)
            
            self.logger.info(f"Excel导出成功: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"Excel导出失败: {e}")
            raise
    
    def _beautify_excel(self, filename: str):
        """
        美化Excel文件
        
        Args:
            filename: Excel文件路径
        """
        try:
            wb = openpyxl.load_workbook(filename)
            
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                
                # 设置标题样式
                if ws.max_row > 0:
                    for cell in ws[1]:
                        cell.font = Font(bold=True, color="FFFFFF")
                        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                        cell.alignment = Alignment(horizontal="center")
                
                # 自动调整列宽
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
                
                # 添加自动筛选
                if self.config.excel_auto_filter and ws.max_row > 1:
                    ws.auto_filter.ref = ws.dimensions
                
                # 冻结首行
                if self.config.excel_freeze_panes and ws.max_row > 1:
                    ws.freeze_panes = "A2"
                
                # 添加图表（仅对产品数据）
                if self.config.excel_include_charts and sheet_name == "产品数据" and ws.max_row > 1:
                    self._add_excel_charts(ws)
            
            wb.save(filename)
            
        except Exception as e:
            self.logger.warning(f"Excel美化失败: {e}")
    
    def _add_excel_charts(self, worksheet):
        """
        添加Excel图表
        
        Args:
            worksheet: Excel工作表
        """
        try:
            # 查找价格列
            price_col = None
            for col in range(1, worksheet.max_column + 1):
                if worksheet.cell(1, col).value and 'price' in str(worksheet.cell(1, col).value).lower():
                    price_col = col
                    break
            
            if price_col and worksheet.max_row > 2:
                # 创建价格分布图表
                chart = BarChart()
                chart.title = "产品价格分布"
                chart.y_axis.title = "价格"
                chart.x_axis.title = "产品"
                
                # 添加数据（最多显示20个产品）
                max_rows = min(worksheet.max_row, 21)
                data = Reference(worksheet, min_col=price_col, min_row=1, max_row=max_rows)
                categories = Reference(worksheet, min_col=1, min_row=2, max_row=max_rows)
                
                chart.add_data(data, titles_from_data=True)
                chart.set_categories(categories)
                
                # 设置图表位置
                chart_col = worksheet.max_column + 2
                worksheet.add_chart(chart, f"{openpyxl.utils.get_column_letter(chart_col)}2")
                
        except Exception as e:
            self.logger.warning(f"添加Excel图表失败: {e}")
    
    def export_xml(self, data: Dict, filename: str = None) -> str:
        """
        导出XML格式
        
        Args:
            data: 要导出的数据
            filename: 文件名（可选）
            
        Returns:
            str: 导出文件路径
        """
        if filename is None:
            filename = self.generate_filename("xml")
        
        try:
            root = ET.Element("CompetitorAnalysis")
            
            # 添加元数据
            if data.get('metadata'):
                metadata_elem = ET.SubElement(root, "Metadata")
                for key, value in data['metadata'].items():
                    elem = ET.SubElement(metadata_elem, key.replace(' ', '_'))
                    elem.text = str(value)
            
            # 添加产品数据
            if data.get('products'):
                products_elem = ET.SubElement(root, "Products")
                for product in data['products']:
                    product_elem = ET.SubElement(products_elem, "Product")
                    for key, value in product.items():
                        elem = ET.SubElement(product_elem, key.replace(' ', '_'))
                        elem.text = str(value) if value is not None else ""
            
            # 添加SEO数据
            if data.get('seo_metrics'):
                seo_elem = ET.SubElement(root, "SEOMetrics")
                for url, metrics in data['seo_metrics'].items():
                    page_elem = ET.SubElement(seo_elem, "Page")
                    page_elem.set("url", url)
                    
                    for key, value in metrics.items():
                        elem = ET.SubElement(page_elem, key.replace(' ', '_'))
                        elem.text = str(value) if value is not None else ""
            
            # 写入文件
            tree = ET.ElementTree(root)
            tree.write(filename, encoding='utf-8', xml_declaration=True)
            
            self.logger.info(f"XML导出成功: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"XML导出失败: {e}")
            raise
    
    def export_sql(self, data: Dict, filename: str = None) -> str:
        """
        导出SQL格式
        
        Args:
            data: 要导出的数据
            filename: 文件名（可选）
            
        Returns:
            str: 导出文件路径
        """
        if filename is None:
            filename = self.generate_filename("sql")
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                # 写入表结构
                f.write("-- 竞品分析数据导出\n")
                f.write(f"-- 导出时间: {datetime.now()}\n\n")
                
                # 产品表
                if data.get('products'):
                    f.write("-- 产品数据表\n")
                    f.write("CREATE TABLE IF NOT EXISTS products (\n")
                    f.write("    id INTEGER PRIMARY KEY AUTOINCREMENT,\n")
                    f.write("    name TEXT,\n")
                    f.write("    price REAL,\n")
                    f.write("    brand TEXT,\n")
                    f.write("    category TEXT,\n")
                    f.write("    description TEXT,\n")
                    f.write("    availability TEXT,\n")
                    f.write("    rating REAL,\n")
                    f.write("    review_count INTEGER,\n")
                    f.write("    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n")
                    f.write(");\n\n")
                    
                    # 插入产品数据
                    for product in data['products']:
                        values = []
                        for field in ['name', 'price', 'brand', 'category', 'description', 'availability', 'rating', 'review_count']:
                            value = product.get(field)
                            if value is None:
                                values.append('NULL')
                            elif isinstance(value, str):
                                values.append(f"'{value.replace("'", "''")}'")  
                            else:
                                values.append(str(value))
                        
                        f.write(f"INSERT INTO products (name, price, brand, category, description, availability, rating, review_count) VALUES ({', '.join(values)});\n")
                    
                    f.write("\n")
                
                # SEO数据表
                if data.get('seo_metrics'):
                    f.write("-- SEO数据表\n")
                    f.write("CREATE TABLE IF NOT EXISTS seo_metrics (\n")
                    f.write("    id INTEGER PRIMARY KEY AUTOINCREMENT,\n")
                    f.write("    url TEXT,\n")
                    f.write("    title_tag TEXT,\n")
                    f.write("    meta_description TEXT,\n")
                    f.write("    seo_score REAL,\n")
                    f.write("    word_count INTEGER,\n")
                    f.write("    internal_links_count INTEGER,\n")
                    f.write("    external_links_count INTEGER,\n")
                    f.write("    images_count INTEGER,\n")
                    f.write("    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n")
                    f.write(");\n\n")
                    
                    # 插入SEO数据
                    for url, metrics in data['seo_metrics'].items():
                        values = [f"'{url}'"]  # URL
                        for field in ['title_tag', 'meta_description', 'seo_score', 'word_count', 'internal_links_count', 'external_links_count', 'images_count']:
                            value = metrics.get(field)
                            if value is None:
                                values.append('NULL')
                            elif isinstance(value, str):
                                values.append(f"'{value.replace("'", "''")}'") 
                            else:
                                values.append(str(value))
                        
                        f.write(f"INSERT INTO seo_metrics (url, title_tag, meta_description, seo_score, word_count, internal_links_count, external_links_count, images_count) VALUES ({', '.join(values)});\n")
            
            self.logger.info(f"SQL导出成功: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"SQL导出失败: {e}")
            raise

class DatabaseExporter:
    """
    数据库导出器
    """
    
    def __init__(self, config: DatabaseConfig):
        """
        初始化数据库导出器
        
        Args:
            config: 数据库配置
        """
        self.config = config
        self.logger = logger
    
    def export_to_sqlite(self, data: Dict) -> str:
        """
        导出到SQLite数据库
        
        Args:
            data: 要导出的数据
            
        Returns:
            str: 数据库文件路径
        """
        try:
            conn = sqlite3.connect(self.config.sqlite_file)
            cursor = conn.cursor()
            
            # 创建产品表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    price REAL,
                    brand TEXT,
                    category TEXT,
                    description TEXT,
                    availability TEXT,
                    rating REAL,
                    review_count INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建SEO表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS seo_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT,
                    title_tag TEXT,
                    meta_description TEXT,
                    seo_score REAL,
                    word_count INTEGER,
                    internal_links_count INTEGER,
                    external_links_count INTEGER,
                    images_count INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 插入产品数据
            if data.get('products'):
                for product in data['products']:
                    cursor.execute("""
                        INSERT INTO products (name, price, brand, category, description, availability, rating, review_count)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        product.get('name'),
                        product.get('price'),
                        product.get('brand'),
                        product.get('category'),
                        product.get('description'),
                        product.get('availability'),
                        product.get('rating'),
                        product.get('review_count')
                    ))
            
            # 插入SEO数据
            if data.get('seo_metrics'):
                for url, metrics in data['seo_metrics'].items():
                    cursor.execute("""
                        INSERT INTO seo_metrics (url, title_tag, meta_description, seo_score, word_count, internal_links_count, external_links_count, images_count)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        url,
                        metrics.get('title_tag'),
                        metrics.get('meta_description'),
                        metrics.get('seo_score'),
                        metrics.get('word_count'),
                        metrics.get('internal_links_count'),
                        metrics.get('external_links_count'),
                        metrics.get('images_count')
                    ))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"SQLite导出成功: {self.config.sqlite_file}")
            return self.config.sqlite_file
            
        except Exception as e:
            self.logger.error(f"SQLite导出失败: {e}")
            raise
    
    def export_to_mongodb(self, data: Dict) -> bool:
        """
        导出到MongoDB
        
        Args:
            data: 要导出的数据
            
        Returns:
            bool: 导出是否成功
        """
        if not pymongo:
            raise ImportError("需要安装 pymongo 库")
        
        try:
            client = pymongo.MongoClient(self.config.mongodb_uri)
            db = client[self.config.mongodb_database]
            collection = db[self.config.mongodb_collection]
            
            # 准备文档
            document = {
                'timestamp': datetime.now(),
                'metadata': data.get('metadata', {}),
                'products': data.get('products', []),
                'seo_metrics': data.get('seo_metrics', {}),
                'competitor_info': data.get('competitor_info', {})
            }
            
            # 插入文档
            result = collection.insert_one(document)
            
            client.close()
            
            self.logger.info(f"MongoDB导出成功: {result.inserted_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"MongoDB导出失败: {e}")
            raise

class APIIntegrator:
    """
    API集成器
    """
    
    def __init__(self, config: APIConfig):
        """
        初始化API集成器
        
        Args:
            config: API配置
        """
        self.config = config
        self.logger = logger
    
    async def send_webhook(self, data: Dict) -> List[bool]:
        """
        发送Webhook通知
        
        Args:
            data: 要发送的数据
            
        Returns:
            List[bool]: 各个webhook的发送结果
        """
        results = []
        
        for url in self.config.webhook_urls:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        url, 
                        json=data, 
                        headers=self.config.webhook_headers
                    ) as response:
                        if response.status == 200:
                            results.append(True)
                            self.logger.info(f"Webhook发送成功: {url}")
                        else:
                            results.append(False)
                            self.logger.error(f"Webhook发送失败: {url} (状态码: {response.status})")
                            
            except Exception as e:
                results.append(False)
                self.logger.error(f"Webhook发送异常: {url} - {e}")
        
        return results
    
    async def send_slack_notification(self, data: Dict) -> bool:
        """
        发送Slack通知
        
        Args:
            data: 要发送的数据
            
        Returns:
            bool: 发送是否成功
        """
        if not self.config.slack_enabled or not self.config.slack_webhook_url:
            return False
        
        try:
            # 构建Slack消息
            message = {
                "channel": self.config.slack_channel,
                "text": "竞品分析报告",
                "attachments": [
                    {
                        "color": "good",
                        "title": "分析结果摘要",
                        "fields": [
                            {
                                "title": "产品数量",
                                "value": str(len(data.get('products', []))),
                                "short": True
                            },
                            {
                                "title": "分析页面",
                                "value": str(len(data.get('seo_metrics', {}))),
                                "short": True
                            },
                            {
                                "title": "分析时间",
                                "value": data.get('metadata', {}).get('export_time', ''),
                                "short": True
                            }
                        ]
                    }
                ]
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.config.slack_webhook_url, json=message) as response:
                    if response.status == 200:
                        self.logger.info("Slack通知发送成功")
                        return True
                    else:
                        self.logger.error(f"Slack通知发送失败: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"Slack通知发送异常: {e}")
            return False

class DataExportManager:
    """
    数据导出管理器
    """
    
    def __init__(self, 
                 export_config: ExportConfig = None,
                 database_config: DatabaseConfig = None,
                 api_config: APIConfig = None):
        """
        初始化数据导出管理器
        
        Args:
            export_config: 导出配置
            database_config: 数据库配置
            api_config: API配置
        """
        self.export_config = export_config or ExportConfig()
        self.database_config = database_config or DatabaseConfig()
        self.api_config = api_config or APIConfig()
        
        self.data_processor = DataProcessor(self.export_config)
        self.file_exporter = FileExporter(self.export_config)
        self.database_exporter = DatabaseExporter(self.database_config)
        self.api_integrator = APIIntegrator(self.api_config)
        
        self.logger = logger
    
    async def export_all(self, analysis_results: Dict) -> Dict[str, Any]:
        """
        执行所有配置的导出
        
        Args:
            analysis_results: 分析结果
            
        Returns:
            Dict[str, Any]: 导出结果摘要
        """
        self.logger.info("开始数据导出")
        
        # 准备导出数据
        export_data = self.data_processor.prepare_export_data(analysis_results)
        
        export_summary = {
            'export_time': datetime.now().isoformat(),
            'files': [],
            'databases': [],
            'api_integrations': [],
            'errors': []
        }
        
        # 文件导出
        try:
            if self.export_config.export_json:
                json_file = self.file_exporter.export_json(export_data)
                export_summary['files'].append(('JSON', json_file))
            
            if self.export_config.export_csv:
                csv_files = self.file_exporter.export_csv(export_data)
                for csv_file in csv_files:
                    export_summary['files'].append(('CSV', csv_file))
            
            if self.export_config.export_excel:
                excel_file = self.file_exporter.export_excel(export_data)
                export_summary['files'].append(('Excel', excel_file))
            
            if self.export_config.export_xml:
                xml_file = self.file_exporter.export_xml(export_data)
                export_summary['files'].append(('XML', xml_file))
            
            if self.export_config.export_sql:
                sql_file = self.file_exporter.export_sql(export_data)
                export_summary['files'].append(('SQL', sql_file))
                
        except Exception as e:
            error_msg = f"文件导出失败: {e}"
            self.logger.error(error_msg)
            export_summary['errors'].append(error_msg)
        
        # 数据库导出
        try:
            sqlite_file = self.database_exporter.export_to_sqlite(export_data)
            export_summary['databases'].append(('SQLite', sqlite_file))
        except Exception as e:
            error_msg = f"SQLite导出失败: {e}"
            self.logger.error(error_msg)
            export_summary['errors'].append(error_msg)
        
        try:
            if pymongo:
                mongodb_result = self.database_exporter.export_to_mongodb(export_data)
                if mongodb_result:
                    export_summary['databases'].append(('MongoDB', '成功'))
        except Exception as e:
            error_msg = f"MongoDB导出失败: {e}"
            self.logger.error(error_msg)
            export_summary['errors'].append(error_msg)
        
        # API集成
        try:
            if self.api_config.webhook_urls:
                webhook_results = await self.api_integrator.send_webhook(export_data)
                success_count = sum(webhook_results)
                export_summary['api_integrations'].append(('Webhook', f"{success_count}/{len(webhook_results)} 成功"))
            
            if self.api_config.slack_enabled:
                slack_result = await self.api_integrator.send_slack_notification(export_data)
                export_summary['api_integrations'].append(('Slack', '成功' if slack_result else '失败'))
                
        except Exception as e:
            error_msg = f"API集成失败: {e}"
            self.logger.error(error_msg)
            export_summary['errors'].append(error_msg)
        
        self.logger.info(f"数据导出完成，共导出 {len(export_summary['files'])} 个文件")
        return export_summary
    
    def print_export_summary(self, export_summary: Dict[str, Any]):
        """
        打印导出摘要
        
        Args:
            export_summary: 导出摘要
        """
        print("\n📊 数据导出摘要")
        print("=" * 50)
        print(f"导出时间: {export_summary['export_time']}")
        
        if export_summary['files']:
            print(f"\n📁 文件导出 ({len(export_summary['files'])} 个):")
            for format_type, filepath in export_summary['files']:
                print(f"   • {format_type}: {filepath}")
        
        if export_summary['databases']:
            print(f"\n🗄️ 数据库导出 ({len(export_summary['databases'])} 个):")
            for db_type, result in export_summary['databases']:
                print(f"   • {db_type}: {result}")
        
        if export_summary['api_integrations']:
            print(f"\n🔗 API集成 ({len(export_summary['api_integrations'])} 个):")
            for api_type, result in export_summary['api_integrations']:
                print(f"   • {api_type}: {result}")
        
        if export_summary['errors']:
            print(f"\n❌ 错误 ({len(export_summary['errors'])} 个):")
            for error in export_summary['errors']:
                print(f"   • {error}")
        
        print("=" * 50)

async def main():
    """
    主函数 - 演示数据导出功能
    """
    # 示例分析结果
    sample_data = {
        'metadata': {
            'export_time': datetime.now().isoformat(),
            'total_products': 2,
            'total_pages': 1
        },
        'products': [
            {
                'name': 'iPhone 15 Pro',
                'price': 7999.0,
                'brand': 'Apple',
                'category': '智能手机',
                'description': '专业级智能手机',
                'availability': '现货',
                'rating': 4.8,
                'review_count': 1250
            },
            {
                'name': 'MacBook Pro',
                'price': 12999.0,
                'brand': 'Apple',
                'category': '笔记本电脑',
                'description': '专业级笔记本电脑',
                'availability': '现货',
                'rating': 4.9,
                'review_count': 890
            }
        ],
        'seo_metrics': {
            'https://www.apple.com': {
                'title_tag': 'Apple官网',
                'meta_description': 'Apple官方网站',
                'seo_score': 85.5,
                'word_count': 1200,
                'internal_links_count': 45,
                'external_links_count': 8,
                'images_count': 25
            }
        },
        'competitor_info': {
            'name': 'Apple',
            'url': 'https://www.apple.com',
            'industry': '消费电子'
        }
    }
    
    # 创建导出管理器
    export_manager = DataExportManager()
    
    # 执行导出
    export_summary = await export_manager.export_all(sample_data)
    
    # 打印摘要
    export_manager.print_export_summary(export_summary)

if __name__ == "__main__":
    asyncio.run(main())