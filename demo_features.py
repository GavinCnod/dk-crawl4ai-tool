#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞品分析工具功能演示脚本
功能：演示应用的各项核心功能
作者：AI助手
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path

def demo_config_management():
    """
    演示配置管理功能
    """
    print("\n🔧 配置管理功能演示")
    print("=" * 40)
    
    from config import ConfigManager
    
    # 创建配置管理器
    config = ConfigManager("demo_config.json")
    
    # 设置一些配置
    config.crawler_config.max_pages = 20
    config.crawler_config.delay_between_requests = 2.0
    config.seo_config.analyze_keywords = True
    config.crawler_config.generate_json_report = True
    config.crawler_config.generate_excel_report = True
    config.crawler_config.generate_markdown_report = True
    
    # 保存配置
    config.save_config()
    
    print(f"✅ 配置已保存到: {config.config_file}")
    print(f"📄 爬虫最大页面数: {config.crawler_config.max_pages}")
    print(f"📄 爬虫延迟: {config.crawler_config.delay_between_requests}秒")
    print(f"📄 启用SEO分析: {config.seo_config.analyze_keywords}")
    print(f"📄 生成JSON报告: {config.crawler_config.generate_json_report}")

def demo_analyzers():
    """
    演示分析器功能
    """
    print("\n🔍 分析器功能演示")
    print("=" * 40)
    
    # 产品分析器
    from product_analyzer import ProductAnalyzer
    product_analyzer = ProductAnalyzer()
    print("✅ 产品分析器已初始化")
    
    # SEO分析器
    from seo_analyzer import SEOAnalyzer
    seo_analyzer = SEOAnalyzer()
    print("✅ SEO分析器已初始化")
    
    # 技术分析器
    from tech_analyzer import TechAnalyzer
    tech_analyzer = TechAnalyzer()
    print("✅ 技术分析器已初始化")
    
    # 关键词分析器
    from keyword_analyzer import IntelligentKeywordAnalyzer
    keyword_analyzer = IntelligentKeywordAnalyzer()
    print("✅ 关键词分析器已初始化")
    
    # 演示分析功能
    sample_html = """
    <html>
    <head>
        <title>测试产品页面</title>
        <meta name="description" content="这是一个测试产品的描述">
        <meta name="keywords" content="测试,产品,演示">
    </head>
    <body>
        <h1>测试产品</h1>
        <div class="price">¥199.99</div>
        <div class="description">这是一个优质的测试产品</div>
    </body>
    </html>
    """
    
    # 产品分析
    product_info = product_analyzer.extract_product_info(sample_html, "https://example.com/product")
    print(f"📦 产品标题: {product_info.name or 'N/A'}")
    print(f"💰 产品价格: {product_info.price or 'N/A'}")
    print(f"🏷️ 产品品牌: {product_info.brand or 'N/A'}")
    print(f"📝 产品描述: {product_info.description[:50] + '...' if product_info.description else 'N/A'}")
    
    # SEO分析
    seo_metrics = seo_analyzer.analyze_seo_metrics(sample_html, "https://example.com/product")
    print(f"📊 SEO分析完成: {type(seo_metrics).__name__}")
    print(f"📋 页面标题: {seo_metrics.title_tag or 'N/A'}")
    print(f"📝 Meta描述: {seo_metrics.meta_description[:50] + '...' if seo_metrics.meta_description else 'N/A'}")
    print(f"🔗 内部链接数: {len(seo_metrics.internal_links)}")
    print(f"🌐 外部链接数: {len(seo_metrics.external_links)}")

def demo_data_export():
    """
    演示数据导出功能
    """
    print("\n📤 数据导出功能演示")
    print("=" * 40)
    
    from data_export import FileExporter, ExportConfig
    
    # 创建导出配置
    export_config = ExportConfig(
        output_directory="demo_exports",
        export_json=True,
        export_excel=True,
        include_timestamp=True
    )
    
    # 创建导出器
    exporter = FileExporter(export_config)
    print("✅ 数据导出器已初始化")
    
    # 创建示例数据
    sample_data = {
        "url": "https://example.com",
        "title": "演示网站",
        "content": "这是演示内容",
        "timestamp": datetime.now().isoformat(),
        "metadata": {"type": "demo", "category": "test"},
        "products": [
            {"name": "演示产品1", "price": "99.99", "brand": "演示品牌"},
            {"name": "演示产品2", "price": "199.99", "brand": "演示品牌"}
        ],
        "seo_data": {
            "title_tag": "演示页面标题",
            "meta_description": "演示页面描述",
            "seo_score": 85
        }
    }
    
    # 导出数据
    output_dir = Path("demo_exports")
    output_dir.mkdir(exist_ok=True)
    
    # 导出JSON
    json_file = exporter.export_json(sample_data)
    print(f"📄 JSON文件已导出: {json_file}")
    print(f"📁 导出目录: {output_dir.absolute()}")

def demo_visualization():
    """
    演示可视化功能
    """
    print("\n📊 可视化功能演示")
    print("=" * 40)
    
    try:
        import visualization
        print("✅ 可视化模块已加载")
        
        # 示例数据
        sample_prices = [99.99, 199.99, 299.99, 399.99, 499.99]
        sample_seo_scores = [85, 92, 78, 88, 95]
        sample_labels = ["产品A", "产品B", "产品C", "产品D", "产品E"]
        
        print(f"📈 价格分布数据: {len(sample_prices)} 个产品")
        print(f"📊 SEO得分数据: {len(sample_seo_scores)} 个网站")
        print("✅ 可视化功能准备就绪")
        print("📊 支持的图表类型: 柱状图、折线图、饼图、散点图")
        
    except Exception as e:
        print(f"⚠️  可视化功能加载失败: {e}")

def demo_monitoring():
    """
    演示监控功能
    """
    print("\n📡 监控功能演示")
    print("=" * 40)
    
    from monitor import CompetitorMonitor, MonitorConfig
    
    # 创建监控配置
    monitor_config = MonitorConfig(
        monitor_interval_hours=24,
        enable_price_monitoring=True,
        enable_content_monitoring=True,
        price_change_threshold=0.05
    )
    
    # 创建监控器
    monitor = CompetitorMonitor()
    print("✅ 竞品监控器已初始化")
    
    # 显示监控配置
    print(f"📊 监控配置:")
    print(f"   监控间隔: {monitor_config.monitor_interval_hours}小时")
    print(f"   价格监控: {'启用' if monitor_config.enable_price_monitoring else '禁用'}")
    print(f"   内容监控: {'启用' if monitor_config.enable_content_monitoring else '禁用'}")
    print(f"   价格变化阈值: {monitor_config.price_change_threshold*100:.1f}%")
    print(f"   邮件通知: {'启用' if monitor_config.enable_email_alerts else '禁用'}")

def main():
    """
    主演示函数
    """
    print("🎯 竞品分析工具 - 功能演示")
    print("=" * 60)
    print("本演示将展示应用的各项核心功能")
    print("=" * 60)
    
    try:
        # 配置管理演示
        demo_config_management()
        
        # 分析器演示
        demo_analyzers()
        
        # 数据导出演示
        demo_data_export()
        
        # 可视化演示
        demo_visualization()
        
        # 监控功能演示
        demo_monitoring()
        
        print("\n" + "=" * 60)
        print("🎉 功能演示完成！")
        print("=" * 60)
        print("\n📋 演示总结:")
        print("✅ 配置管理 - 支持灵活的配置设置和管理")
        print("✅ 多种分析器 - 产品、SEO、技术、关键词分析")
        print("✅ 数据导出 - 支持JSON、Excel等多种格式")
        print("✅ 可视化功能 - 图表和数据可视化")
        print("✅ 实时监控 - 爬取过程监控和统计")
        print("\n🚀 应用已准备就绪，可以开始使用！")
        
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👋 演示被用户中断")
        exit(1)