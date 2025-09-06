#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞品分析工具配置文件
功能：配置爬取参数、分析选项和竞品列表
作者：AI助手
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
import json
from pathlib import Path

@dataclass
class CrawlerConfig:
    """
    爬取器配置类
    """
    # 基础爬取配置
    max_depth: int = 3  # 最大爬取深度
    max_pages: int = 50  # 最大页面数量
    delay_between_requests: float = 1.0  # 请求间隔（秒）
    timeout: int = 30  # 请求超时时间（秒）
    
    # 分析功能开关
    enable_product_analysis: bool = True  # 启用产品分析
    enable_seo_analysis: bool = True  # 启用SEO分析
    enable_image_download: bool = True  # 启用图片下载
    
    # 输出配置
    output_dir: str = "downloads"  # 输出目录
    reports_dir: str = "reports"  # 报告目录
    generate_json_report: bool = True  # 生成JSON报告
    generate_excel_report: bool = True  # 生成Excel报告
    generate_markdown_report: bool = True  # 生成Markdown报告
    
    # 过滤配置
    allowed_domains: List[str] = None  # 允许的域名列表
    blocked_extensions: List[str] = None  # 屏蔽的文件扩展名
    
    def __post_init__(self):
        """初始化后处理"""
        if self.allowed_domains is None:
            self.allowed_domains = []
        if self.blocked_extensions is None:
            self.blocked_extensions = ['.pdf', '.doc', '.docx', '.zip', '.rar']

@dataclass
class ProductAnalysisConfig:
    """
    产品分析配置类
    """
    # 产品识别关键词
    product_keywords: List[str] = None
    price_keywords: List[str] = None
    brand_keywords: List[str] = None
    
    # 分析选项
    extract_specifications: bool = True  # 提取规格参数
    extract_features: bool = True  # 提取产品特性
    extract_reviews: bool = True  # 提取评价信息
    extract_images: bool = True  # 提取产品图片
    
    # 价格分析
    currency_symbols: List[str] = None  # 货币符号
    price_range_analysis: bool = True  # 价格区间分析
    
    def __post_init__(self):
        """初始化后处理"""
        if self.product_keywords is None:
            self.product_keywords = [
                'product', 'item', '产品', '商品', 'goods',
                'model', '型号', 'series', '系列'
            ]
        
        if self.price_keywords is None:
            self.price_keywords = [
                'price', 'cost', '价格', '价钱', '售价',
                'yuan', 'dollar', 'euro', '元', '$', '€', '¥'
            ]
        
        if self.brand_keywords is None:
            self.brand_keywords = [
                'brand', 'manufacturer', '品牌', '厂商',
                'company', '公司', 'corp', 'ltd'
            ]
        
        if self.currency_symbols is None:
            self.currency_symbols = ['$', '€', '¥', '￥', '元', 'USD', 'EUR', 'CNY']

@dataclass
class SEOAnalysisConfig:
    """
    SEO分析配置类
    """
    # 分析选项
    analyze_title_tags: bool = True  # 分析标题标签
    analyze_meta_description: bool = True  # 分析Meta描述
    analyze_headings: bool = True  # 分析标题结构
    analyze_keywords: bool = True  # 分析关键词
    analyze_links: bool = True  # 分析链接结构
    analyze_images: bool = True  # 分析图片优化
    
    # 关键词分析
    min_keyword_length: int = 2  # 最小关键词长度
    max_keywords: int = 50  # 最大关键词数量
    keyword_density_threshold: float = 3.0  # 关键词密度阈值(%)
    
    # SEO评分权重
    title_weight: float = 0.2  # 标题权重
    meta_weight: float = 0.15  # Meta描述权重
    content_weight: float = 0.25  # 内容权重
    structure_weight: float = 0.2  # 结构权重
    links_weight: float = 0.1  # 链接权重
    images_weight: float = 0.1  # 图片权重
    
    # 停用词列表
    stop_words: List[str] = None
    
    def __post_init__(self):
        """初始化后处理"""
        if self.stop_words is None:
            self.stop_words = [
                # 英文停用词
                'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
                'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be',
                'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                'would', 'could', 'should', 'may', 'might', 'can', 'this',
                'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it',
                'we', 'they', 'me', 'him', 'her', 'us', 'them',
                # 中文停用词
                '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
                '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
                '你', '会', '着', '没有', '看', '好', '自己', '这', '那',
                '能', '而', '可以', '还', '比', '或者', '但是', '因为', '所以'
            ]

@dataclass
class CompetitorInfo:
    """
    竞品信息类
    """
    name: str  # 竞品名称
    url: str  # 竞品网站URL
    industry: str = ""  # 行业分类
    description: str = ""  # 竞品描述
    priority: int = 1  # 分析优先级 (1-5, 5最高)
    custom_config: Optional[Dict] = None  # 自定义配置
    
    def __post_init__(self):
        """初始化后处理"""
        if self.custom_config is None:
            self.custom_config = {}

class ConfigManager:
    """
    配置管理器
    """
    
    def __init__(self, config_file: str = "competitor_config.json"):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        
        # 默认配置
        self.crawler_config = CrawlerConfig()
        self.product_config = ProductAnalysisConfig()
        self.seo_config = SEOAnalysisConfig()
        self.competitors: List[CompetitorInfo] = []
        
        # 加载配置文件
        self.load_config()
    
    def load_config(self):
        """
        从文件加载配置
        """
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # 加载爬取器配置
                if 'crawler' in config_data:
                    crawler_data = config_data['crawler']
                    for key, value in crawler_data.items():
                        if hasattr(self.crawler_config, key):
                            setattr(self.crawler_config, key, value)
                
                # 加载产品分析配置
                if 'product_analysis' in config_data:
                    product_data = config_data['product_analysis']
                    for key, value in product_data.items():
                        if hasattr(self.product_config, key):
                            setattr(self.product_config, key, value)
                
                # 加载SEO分析配置
                if 'seo_analysis' in config_data:
                    seo_data = config_data['seo_analysis']
                    for key, value in seo_data.items():
                        if hasattr(self.seo_config, key):
                            setattr(self.seo_config, key, value)
                
                # 加载竞品列表
                if 'competitors' in config_data:
                    self.competitors = [
                        CompetitorInfo(**comp) for comp in config_data['competitors']
                    ]
                
                print(f"✅ 配置文件加载成功: {self.config_file}")
                
            except Exception as e:
                print(f"⚠️ 配置文件加载失败: {e}，使用默认配置")
        else:
            print("📝 配置文件不存在，创建默认配置")
            self.save_config()
    
    def save_config(self):
        """
        保存配置到文件
        """
        try:
            config_data = {
                'crawler': self.crawler_config.__dict__,
                'product_analysis': self.product_config.__dict__,
                'seo_analysis': self.seo_config.__dict__,
                'competitors': [comp.__dict__ for comp in self.competitors]
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 配置文件保存成功: {self.config_file}")
            
        except Exception as e:
            print(f"❌ 配置文件保存失败: {e}")
    
    def add_competitor(self, name: str, url: str, industry: str = "", 
                      description: str = "", priority: int = 1):
        """
        添加竞品
        
        Args:
            name: 竞品名称
            url: 竞品网站URL
            industry: 行业分类
            description: 竞品描述
            priority: 分析优先级
        """
        competitor = CompetitorInfo(
            name=name,
            url=url,
            industry=industry,
            description=description,
            priority=priority
        )
        self.competitors.append(competitor)
        print(f"✅ 已添加竞品: {name}")
    
    def remove_competitor(self, name: str):
        """
        移除竞品
        
        Args:
            name: 竞品名称
        """
        self.competitors = [comp for comp in self.competitors if comp.name != name]
        print(f"✅ 已移除竞品: {name}")
    
    def get_competitors_by_priority(self, min_priority: int = 1) -> List[CompetitorInfo]:
        """
        按优先级获取竞品列表
        
        Args:
            min_priority: 最小优先级
            
        Returns:
            List[CompetitorInfo]: 竞品列表
        """
        return sorted(
            [comp for comp in self.competitors if comp.priority >= min_priority],
            key=lambda x: x.priority,
            reverse=True
        )
    
    def print_config_summary(self):
        """
        打印配置摘要
        """
        print("\n📋 当前配置摘要")
        print("=" * 50)
        
        print(f"🕷️ 爬取配置:")
        print(f"   - 最大深度: {self.crawler_config.max_depth}")
        print(f"   - 最大页面: {self.crawler_config.max_pages}")
        print(f"   - 请求间隔: {self.crawler_config.delay_between_requests}秒")
        print(f"   - 产品分析: {'✅' if self.crawler_config.enable_product_analysis else '❌'}")
        print(f"   - SEO分析: {'✅' if self.crawler_config.enable_seo_analysis else '❌'}")
        
        print(f"\n🛍️ 产品分析配置:")
        print(f"   - 提取规格: {'✅' if self.product_config.extract_specifications else '❌'}")
        print(f"   - 提取特性: {'✅' if self.product_config.extract_features else '❌'}")
        print(f"   - 提取评价: {'✅' if self.product_config.extract_reviews else '❌'}")
        
        print(f"\n🔍 SEO分析配置:")
        print(f"   - 关键词分析: {'✅' if self.seo_config.analyze_keywords else '❌'}")
        print(f"   - 链接分析: {'✅' if self.seo_config.analyze_links else '❌'}")
        print(f"   - 最大关键词: {self.seo_config.max_keywords}")
        
        print(f"\n🏢 竞品列表 ({len(self.competitors)}个):")
        for comp in self.competitors:
            print(f"   - {comp.name} (优先级: {comp.priority}) - {comp.url}")
        
        print("\n" + "=" * 50)

# 创建默认配置示例
def create_sample_config():
    """
    创建示例配置文件
    """
    config_manager = ConfigManager("sample_config.json")
    
    # 添加示例竞品
    config_manager.add_competitor(
        name="示例竞品A",
        url="https://example-a.com",
        industry="电子产品",
        description="主要竞争对手，产品线相似",
        priority=5
    )
    
    config_manager.add_competitor(
        name="示例竞品B",
        url="https://example-b.com",
        industry="电子产品",
        description="新兴竞争对手，价格优势明显",
        priority=3
    )
    
    # 自定义配置
    config_manager.crawler_config.max_depth = 2
    config_manager.crawler_config.max_pages = 30
    config_manager.product_config.extract_reviews = False
    config_manager.seo_config.max_keywords = 30
    
    # 保存配置
    config_manager.save_config()
    
    # 打印配置摘要
    config_manager.print_config_summary()
    
    return config_manager

if __name__ == "__main__":
    # 创建示例配置
    print("🚀 创建示例配置文件")
    create_sample_config()