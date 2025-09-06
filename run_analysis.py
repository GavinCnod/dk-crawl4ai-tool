#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞品分析工具启动脚本
功能：提供简单的命令行界面来运行竞品分析
作者：AI助手
"""

import asyncio
import argparse
import sys
from pathlib import Path
from typing import List, Optional

# 导入自定义模块
from enhanced_crawler import EnhancedCompetitorCrawler, analyze_competitor
from config import ConfigManager, CompetitorInfo

class CompetitorAnalysisRunner:
    """
    竞品分析运行器
    """
    
    def __init__(self, config_file: str = "competitor_config.json"):
        """
        初始化分析运行器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_manager = ConfigManager(config_file)
        print("🚀 竞品分析工具已启动")
        print("=" * 50)
    
    async def run_single_analysis(self, url: str, name: str = ""):
        """
        运行单个网站分析
        
        Args:
            url: 网站URL
            name: 网站名称
        """
        if not name:
            name = f"网站_{url.split('//')[-1].split('/')[0]}"
        
        print(f"\n📍 开始分析: {name}")
        print(f"🔗 URL: {url}")
        
        try:
            # 创建爬取器
            crawler = EnhancedCompetitorCrawler(
                max_depth=self.config_manager.crawler_config.max_depth,
                enable_analysis=(
                    self.config_manager.crawler_config.enable_product_analysis or
                    self.config_manager.crawler_config.enable_seo_analysis
                )
            )
            
            # 开始分析
            await crawler.start_crawling(url, name)
            
            # 显示结果
            self._print_analysis_results(crawler, name)
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")
            return False
        
        return True
    
    async def run_batch_analysis(self, min_priority: int = 1):
        """
        批量运行竞品分析
        
        Args:
            min_priority: 最小优先级
        """
        competitors = self.config_manager.get_competitors_by_priority(min_priority)
        
        if not competitors:
            print("⚠️ 没有找到符合条件的竞品")
            print("💡 请先使用 --add-competitor 添加竞品，或检查配置文件")
            return
        
        print(f"\n📊 开始批量分析 {len(competitors)} 个竞品")
        print("=" * 50)
        
        success_count = 0
        total_count = len(competitors)
        
        for i, competitor in enumerate(competitors, 1):
            print(f"\n[{i}/{total_count}] 分析进度")
            
            success = await self.run_single_analysis(competitor.url, competitor.name)
            if success:
                success_count += 1
            
            # 添加延迟避免过于频繁的请求
            if i < total_count:
                delay = self.config_manager.crawler_config.delay_between_requests
                print(f"⏱️ 等待 {delay} 秒后继续...")
                await asyncio.sleep(delay)
        
        # 显示总结
        print(f"\n✅ 批量分析完成!")
        print(f"📈 成功: {success_count}/{total_count}")
        print(f"📁 报告保存在: {self.config_manager.crawler_config.reports_dir}/ 目录")
    
    def _print_analysis_results(self, crawler: EnhancedCompetitorCrawler, name: str):
        """
        打印分析结果摘要
        
        Args:
            crawler: 爬取器实例
            name: 网站名称
        """
        results = crawler.analysis_results
        summary = results['crawl_summary']
        
        print(f"\n🎉 {name} 分析完成!")
        print(f"⏱️ 用时: {summary.get('duration_seconds', 0):.1f} 秒")
        print(f"📄 页面数: {summary.get('pages_crawled', 0)}")
        print(f"🛍️ 产品数: {len(results['products'])}")
        print(f"📊 SEO分析: {len(results['seo_metrics'])} 个页面")
        
        if results['products']:
            print(f"\n🛍️ 发现的产品:")
            for i, product in enumerate(results['products'][:5], 1):
                product_dict = crawler.product_analyzer.to_dict(product)
                print(f"   {i}. {product_dict['name']} - {product_dict['price']} {product_dict['currency']}")
            
            if len(results['products']) > 5:
                print(f"   ... 还有 {len(results['products']) - 5} 个产品")
        
        if results['seo_metrics']:
            scores = [m.seo_score for m in results['seo_metrics']]
            avg_score = sum(scores) / len(scores)
            print(f"\n📈 SEO平均得分: {avg_score:.1f}/100")
    
    def add_competitor(self, name: str, url: str, industry: str = "", 
                      description: str = "", priority: int = 1):
        """
        添加竞品
        
        Args:
            name: 竞品名称
            url: 竞品URL
            industry: 行业
            description: 描述
            priority: 优先级
        """
        self.config_manager.add_competitor(name, url, industry, description, priority)
        self.config_manager.save_config()
    
    def list_competitors(self):
        """
        列出所有竞品
        """
        competitors = self.config_manager.competitors
        
        if not competitors:
            print("📝 暂无竞品信息")
            return
        
        print(f"\n🏢 竞品列表 ({len(competitors)}个):")
        print("=" * 70)
        
        for i, comp in enumerate(competitors, 1):
            print(f"{i:2d}. {comp.name}")
            print(f"    🔗 URL: {comp.url}")
            print(f"    🏭 行业: {comp.industry or '未分类'}")
            print(f"    ⭐ 优先级: {comp.priority}/5")
            if comp.description:
                print(f"    📝 描述: {comp.description}")
            print()
    
    def show_config(self):
        """
        显示当前配置
        """
        self.config_manager.print_config_summary()

def create_argument_parser():
    """
    创建命令行参数解析器
    
    Returns:
        argparse.ArgumentParser: 参数解析器
    """
    parser = argparse.ArgumentParser(
        description="竞品分析工具 - 智能爬取和分析竞争对手网站",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python run_analysis.py --url https://example.com --name "示例网站"
  python run_analysis.py --batch --min-priority 3
  python run_analysis.py --add-competitor "竞品A" "https://competitor-a.com" --industry "电子产品"
  python run_analysis.py --list-competitors
  python run_analysis.py --config
        """
    )
    
    # 分析模式
    analysis_group = parser.add_mutually_exclusive_group()
    analysis_group.add_argument(
        '--url', '-u',
        type=str,
        help='分析单个网站URL'
    )
    analysis_group.add_argument(
        '--batch', '-b',
        action='store_true',
        help='批量分析配置文件中的竞品'
    )
    
    # 单个分析选项
    parser.add_argument(
        '--name', '-n',
        type=str,
        help='网站名称（配合 --url 使用）'
    )
    
    # 批量分析选项
    parser.add_argument(
        '--min-priority',
        type=int,
        default=1,
        help='批量分析的最小优先级（1-5，默认1）'
    )
    
    # 竞品管理
    parser.add_argument(
        '--add-competitor',
        nargs=2,
        metavar=('NAME', 'URL'),
        help='添加竞品：名称 URL'
    )
    parser.add_argument(
        '--industry',
        type=str,
        default='',
        help='行业分类（配合 --add-competitor 使用）'
    )
    parser.add_argument(
        '--description',
        type=str,
        default='',
        help='竞品描述（配合 --add-competitor 使用）'
    )
    parser.add_argument(
        '--priority',
        type=int,
        default=1,
        choices=range(1, 6),
        help='优先级 1-5（配合 --add-competitor 使用，默认1）'
    )
    
    # 信息查看
    parser.add_argument(
        '--list-competitors', '-l',
        action='store_true',
        help='列出所有竞品'
    )
    parser.add_argument(
        '--config', '-c',
        action='store_true',
        help='显示当前配置'
    )
    
    # 配置文件
    parser.add_argument(
        '--config-file',
        type=str,
        default='competitor_config.json',
        help='配置文件路径（默认: competitor_config.json）'
    )
    
    return parser

async def main():
    """
    主函数
    """
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # 创建分析运行器
    runner = CompetitorAnalysisRunner(args.config_file)
    
    try:
        # 添加竞品
        if args.add_competitor:
            name, url = args.add_competitor
            runner.add_competitor(
                name=name,
                url=url,
                industry=args.industry,
                description=args.description,
                priority=args.priority
            )
            print(f"✅ 竞品 '{name}' 已添加到配置文件")
            return
        
        # 列出竞品
        if args.list_competitors:
            runner.list_competitors()
            return
        
        # 显示配置
        if args.config:
            runner.show_config()
            return
        
        # 单个网站分析
        if args.url:
            await runner.run_single_analysis(args.url, args.name or "")
            return
        
        # 批量分析
        if args.batch:
            await runner.run_batch_analysis(args.min_priority)
            return
        
        # 如果没有指定操作，显示帮助
        parser.print_help()
        
        # 提供交互式选择
        print("\n💡 快速开始:")
        print("1. 分析单个网站: python run_analysis.py --url https://example.com")
        print("2. 添加竞品: python run_analysis.py --add-competitor '竞品名' 'https://example.com'")
        print("3. 批量分析: python run_analysis.py --batch")
        print("4. 查看竞品: python run_analysis.py --list-competitors")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 运行出错: {e}")
        import traceback
        traceback.print_exc()

def interactive_mode():
    """
    交互式模式
    """
    print("🎯 竞品分析工具 - 交互式模式")
    print("=" * 50)
    
    runner = CompetitorAnalysisRunner()
    
    while True:
        print("\n📋 请选择操作:")
        print("1. 分析单个网站")
        print("2. 批量分析竞品")
        print("3. 添加竞品")
        print("4. 查看竞品列表")
        print("5. 查看配置")
        print("0. 退出")
        
        try:
            choice = input("\n请输入选项 (0-5): ").strip()
            
            if choice == '0':
                print("👋 再见!")
                break
            elif choice == '1':
                url = input("请输入网站URL: ").strip()
                name = input("请输入网站名称 (可选): ").strip()
                if url:
                    asyncio.run(runner.run_single_analysis(url, name))
            elif choice == '2':
                min_priority = input("请输入最小优先级 (1-5, 默认1): ").strip()
                min_priority = int(min_priority) if min_priority.isdigit() else 1
                asyncio.run(runner.run_batch_analysis(min_priority))
            elif choice == '3':
                name = input("请输入竞品名称: ").strip()
                url = input("请输入竞品URL: ").strip()
                industry = input("请输入行业分类 (可选): ").strip()
                description = input("请输入竞品描述 (可选): ").strip()
                priority = input("请输入优先级 (1-5, 默认1): ").strip()
                priority = int(priority) if priority.isdigit() and 1 <= int(priority) <= 5 else 1
                
                if name and url:
                    runner.add_competitor(name, url, industry, description, priority)
            elif choice == '4':
                runner.list_competitors()
            elif choice == '5':
                runner.show_config()
            else:
                print("❌ 无效选项，请重新选择")
                
        except KeyboardInterrupt:
            print("\n\n⏹️ 用户中断操作")
            break
        except Exception as e:
            print(f"❌ 操作失败: {e}")

if __name__ == "__main__":
    # 检查是否有命令行参数
    if len(sys.argv) > 1:
        # 命令行模式
        asyncio.run(main())
    else:
        # 交互式模式
        interactive_mode()