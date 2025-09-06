#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞品分析工具演示脚本
功能：展示工具的主要功能和使用方法
作者：AI助手
"""

import asyncio
import sys
from pathlib import Path

# 导入自定义模块
from enhanced_crawler import EnhancedCompetitorCrawler
from config import ConfigManager
from product_analyzer import ProductAnalyzer
from seo_analyzer import SEOAnalyzer

class DemoRunner:
    """
    演示运行器
    """
    
    def __init__(self):
        """
        初始化演示运行器
        """
        self.config_manager = ConfigManager("demo_config.json")
        print("🎯 竞品分析工具演示")
        print("=" * 50)
    
    def setup_demo_config(self):
        """
        设置演示配置
        """
        print("\n📋 设置演示配置...")
        
        # 基础配置
        self.config_manager.crawler_config.max_depth = 2
        self.config_manager.crawler_config.max_pages = 10
        self.config_manager.crawler_config.delay_between_requests = 2.0
        
        # 启用所有分析功能
        self.config_manager.crawler_config.enable_product_analysis = True
        self.config_manager.crawler_config.enable_seo_analysis = True
        self.config_manager.crawler_config.enable_image_download = True
        
        # 报告配置
        self.config_manager.crawler_config.generate_json_report = True
        self.config_manager.crawler_config.generate_excel_report = True
        self.config_manager.crawler_config.generate_markdown_report = True
        
        # 添加演示竞品（使用示例网站）
        demo_competitors = [
            {
                "name": "Apple官网",
                "url": "https://www.apple.com",
                "industry": "消费电子",
                "description": "全球知名科技公司，iPhone、iPad等产品制造商",
                "priority": 5
            },
            {
                "name": "小米官网",
                "url": "https://www.mi.com",
                "industry": "消费电子",
                "description": "中国知名智能手机和IoT设备制造商",
                "priority": 4
            },
            {
                "name": "华为官网",
                "url": "https://www.huawei.com",
                "industry": "通信设备",
                "description": "全球领先的ICT基础设施和智能终端提供商",
                "priority": 4
            }
        ]
        
        # 清空现有竞品并添加演示竞品
        self.config_manager.competitors = []
        for comp in demo_competitors:
            self.config_manager.add_competitor(
                name=comp["name"],
                url=comp["url"],
                industry=comp["industry"],
                description=comp["description"],
                priority=comp["priority"]
            )
        
        # 保存配置
        self.config_manager.save_config()
        print("✅ 演示配置设置完成")
    
    def demo_config_management(self):
        """
        演示配置管理功能
        """
        print("\n🔧 配置管理演示")
        print("-" * 30)
        
        # 显示当前配置
        self.config_manager.print_config_summary()
        
        # 演示配置修改
        print("\n📝 修改配置示例:")
        original_depth = self.config_manager.crawler_config.max_depth
        self.config_manager.crawler_config.max_depth = 1
        print(f"   爬取深度: {original_depth} → {self.config_manager.crawler_config.max_depth}")
        
        # 恢复原配置
        self.config_manager.crawler_config.max_depth = original_depth
        print(f"   已恢复: {self.config_manager.crawler_config.max_depth}")
    
    def demo_product_analyzer(self):
        """
        演示产品分析功能
        """
        print("\n🛍️ 产品分析演示")
        print("-" * 30)
        
        # 创建产品分析器
        analyzer = ProductAnalyzer()
        
        # 模拟HTML内容
        sample_html = """
        <div class="product">
            <h1>iPhone 15 Pro</h1>
            <div class="price">¥7999</div>
            <div class="brand">Apple</div>
            <div class="description">配备A17 Pro芯片的专业级智能手机</div>
            <ul class="features">
                <li>6.1英寸Super Retina XDR显示屏</li>
                <li>A17 Pro芯片</li>
                <li>专业级摄像头系统</li>
                <li>钛金属设计</li>
            </ul>
            <div class="availability">现货</div>
            <div class="rating">4.8分 (1250条评价)</div>
        </div>
        """
        
        # 提取产品信息
        product_info = analyzer.extract_product_info(sample_html, "https://example.com/iphone15pro")
        
        # 显示结果
        print("📱 提取的产品信息:")
        product_dict = analyzer.to_dict(product_info)
        for key, value in product_dict.items():
            if value and value != "未知" and value != []:
                print(f"   {key}: {value}")
    
    def demo_seo_analyzer(self):
        """
        演示SEO分析功能
        """
        print("\n📊 SEO分析演示")
        print("-" * 30)
        
        # 创建SEO分析器
        analyzer = SEOAnalyzer()
        
        # 模拟HTML内容
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>iPhone 15 Pro - Apple官网</title>
            <meta name="description" content="探索iPhone 15 Pro的强大功能，配备A17 Pro芯片，专业级摄像头系统，钛金属设计。">
        </head>
        <body>
            <h1>iPhone 15 Pro</h1>
            <h2>设计与显示</h2>
            <p>iPhone 15 Pro采用钛金属设计，配备6.1英寸Super Retina XDR显示屏。</p>
            <h2>性能</h2>
            <p>A17 Pro芯片提供卓越的性能和能效。</p>
            <h2>摄像头</h2>
            <p>专业级摄像头系统，支持4K视频录制。</p>
            <a href="/iphone">查看所有iPhone</a>
            <a href="https://support.apple.com">技术支持</a>
            <img src="iphone15pro.jpg" alt="iPhone 15 Pro产品图">
            <img src="camera.jpg" alt="摄像头特写">
        </body>
        </html>
        """
        
        # 分析SEO指标
        seo_metrics = analyzer.analyze_seo_metrics(sample_html, "https://www.apple.com/iphone-15-pro")
        
        # 显示结果
        print("📈 SEO分析结果:")
        seo_dict = analyzer.to_dict(seo_metrics)
        
        # 显示关键指标
        key_metrics = {
            'title_tag': '页面标题',
            'meta_description': 'Meta描述',
            'word_count': '词数统计',
            'seo_score': 'SEO得分',
            'content_structure_score': '内容结构得分'
        }
        
        for key, label in key_metrics.items():
            if key in seo_dict:
                value = seo_dict[key]
                if key == 'seo_score' or key == 'content_structure_score':
                    print(f"   {label}: {value:.1f}/100")
                else:
                    print(f"   {label}: {value}")
        
        # 显示关键词分析
        if seo_dict.get('top_keywords'):
            print("\n🔍 热门关键词:")
            for word, count in seo_dict['top_keywords'][:5]:
                density = seo_dict['keyword_density'].get(word, 0)
                print(f"   {word}: {count}次 ({density:.1f}%)")
        
        # 显示优化建议
        if seo_dict.get('recommendations'):
            print("\n💡 优化建议:")
            for rec in seo_dict['recommendations'][:3]:
                print(f"   • {rec}")
    
    async def demo_single_analysis(self):
        """
        演示单个网站分析
        """
        print("\n🔍 单个网站分析演示")
        print("-" * 30)
        
        # 选择一个演示网站（使用较小的深度和页面数）
        demo_url = "https://example.com"  # 使用example.com作为安全的演示网站
        demo_name = "Example网站"
        
        print(f"📍 分析目标: {demo_name}")
        print(f"🔗 URL: {demo_url}")
        print("⚠️ 注意: 这是一个演示，实际分析可能需要更多时间")
        
        try:
            # 创建爬取器（使用较小的配置）
            crawler = EnhancedCompetitorCrawler(
                max_depth=1,  # 只爬取首页
                enable_analysis=True
            )
            
            print("\n🚀 开始分析...")
            await crawler.start_crawling(demo_url, demo_name)
            
            # 显示结果摘要
            results = crawler.analysis_results
            summary = results['crawl_summary']
            
            print(f"\n✅ 分析完成!")
            print(f"   ⏱️ 用时: {summary.get('duration_seconds', 0):.1f} 秒")
            print(f"   📄 页面数: {summary.get('pages_crawled', 0)}")
            print(f"   🛍️ 产品数: {len(results['products'])}")
            print(f"   📊 SEO分析: {len(results['seo_metrics'])} 个页面")
            
        except Exception as e:
            print(f"❌ 演示分析失败: {e}")
            print("💡 这可能是网络问题或网站访问限制")
    
    def demo_report_formats(self):
        """
        演示报告格式
        """
        print("\n📋 报告格式演示")
        print("-" * 30)
        
        # 检查reports目录
        reports_dir = Path("reports")
        if reports_dir.exists():
            report_files = list(reports_dir.glob("*"))
            if report_files:
                print(f"📁 发现 {len(report_files)} 个报告文件:")
                for file in report_files[:5]:  # 只显示前5个
                    file_size = file.stat().st_size if file.is_file() else 0
                    print(f"   📄 {file.name} ({file_size} bytes)")
                
                if len(report_files) > 5:
                    print(f"   ... 还有 {len(report_files) - 5} 个文件")
            else:
                print("📝 暂无报告文件")
        else:
            print("📁 reports目录不存在")
        
        print("\n📊 支持的报告格式:")
        print("   • JSON: 详细的结构化数据，适合程序处理")
        print("   • Excel: 表格形式，适合数据分析和图表")
        print("   • Markdown: 可读性强，适合文档和展示")
    
    def show_menu(self):
        """
        显示演示菜单
        """
        print("\n📋 演示菜单")
        print("=" * 30)
        print("1. 配置管理演示")
        print("2. 产品分析演示")
        print("3. SEO分析演示")
        print("4. 单个网站分析演示")
        print("5. 报告格式演示")
        print("6. 查看演示配置")
        print("7. 运行完整演示")
        print("0. 退出演示")
        print("-" * 30)
    
    async def run_full_demo(self):
        """
        运行完整演示
        """
        print("\n🎬 运行完整演示")
        print("=" * 50)
        
        demos = [
            ("配置管理", self.demo_config_management),
            ("产品分析", self.demo_product_analyzer),
            ("SEO分析", self.demo_seo_analyzer),
            ("报告格式", self.demo_report_formats)
        ]
        
        for i, (name, demo_func) in enumerate(demos, 1):
            print(f"\n[{i}/{len(demos)}] {name}演示")
            if asyncio.iscoroutinefunction(demo_func):
                await demo_func()
            else:
                demo_func()
            
            if i < len(demos):
                input("\n按回车键继续下一个演示...")
        
        print("\n🎉 完整演示结束!")
    
    async def run_interactive_demo(self):
        """
        运行交互式演示
        """
        while True:
            self.show_menu()
            
            try:
                choice = input("\n请选择演示项目 (0-7): ").strip()
                
                if choice == '0':
                    print("\n👋 演示结束，感谢使用!")
                    break
                elif choice == '1':
                    self.demo_config_management()
                elif choice == '2':
                    self.demo_product_analyzer()
                elif choice == '3':
                    self.demo_seo_analyzer()
                elif choice == '4':
                    await self.demo_single_analysis()
                elif choice == '5':
                    self.demo_report_formats()
                elif choice == '6':
                    self.config_manager.print_config_summary()
                elif choice == '7':
                    await self.run_full_demo()
                else:
                    print("❌ 无效选项，请重新选择")
                
                if choice != '0':
                    input("\n按回车键返回菜单...")
                    
            except KeyboardInterrupt:
                print("\n\n⏹️ 用户中断演示")
                break
            except Exception as e:
                print(f"❌ 演示出错: {e}")
                input("按回车键继续...")

async def main():
    """
    主函数
    """
    demo = DemoRunner()
    
    # 设置演示配置
    demo.setup_demo_config()
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == '--full':
        # 运行完整演示
        await demo.run_full_demo()
    else:
        # 运行交互式演示
        print("\n💡 提示: 使用 'python demo.py --full' 可以运行完整演示")
        await demo.run_interactive_demo()

if __name__ == "__main__":
    print("🎯 竞品分析工具 - 功能演示")
    print("=" * 50)
    print("本演示将展示工具的主要功能和使用方法")
    print("包括配置管理、产品分析、SEO分析等功能")
    print("=" * 50)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示运行出错: {e}")
        import traceback
        traceback.print_exc()