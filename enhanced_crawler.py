#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版网页爬取工具
功能：集成产品分析和SEO分析功能的竞品数据采集工具
作者：AI助手
"""

import asyncio
import os
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import logging

# 导入现有模块
from main import DeepWebCrawler
from product_analyzer import ProductAnalyzer, ProductInfo
from seo_analyzer import SEOAnalyzer, SEOMetrics

class EnhancedCompetitorCrawler(DeepWebCrawler):
    """
    增强版竞品爬取器
    集成产品分析和SEO分析功能
    """
    
    def __init__(self, max_depth: int = 5, enable_analysis: bool = True):
        """
        初始化增强版爬取器
        
        Args:
            max_depth: 最大爬取深度
            enable_analysis: 是否启用分析功能
        """
        super().__init__(max_depth)
        self.enable_analysis = enable_analysis
        
        # 初始化分析器
        if enable_analysis:
            self.product_analyzer = ProductAnalyzer()
            self.seo_analyzer = SEOAnalyzer()
        
        # 分析结果存储
        self.analysis_results = {
            'products': [],
            'seo_metrics': [],
            'crawl_summary': {}
        }
        
        # 配置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    async def save_page_content(self, url: str, content: str, title: str):
        """
        保存页面内容并进行分析
        
        Args:
            url: 页面URL
            content: 页面内容
            title: 页面标题
        """
        # 调用父类方法保存基础内容
        await super().save_page_content(url, content, title)
        
        # 如果启用分析功能，进行深度分析
        if self.enable_analysis:
            await self._analyze_page_content(url, content, title)
    
    async def _analyze_page_content(self, url: str, content: str, title: str):
        """
        分析页面内容
        
        Args:
            url: 页面URL
            content: 页面内容
            title: 页面标题
        """
        try:
            self.logger.info(f"开始分析页面: {title}")
            
            # 产品信息分析
            product_info = self.product_analyzer.extract_product_info(content, url)
            if product_info.name and product_info.name != "未知产品":
                self.analysis_results['products'].append(product_info)
                self.logger.info(f"提取到产品信息: {product_info.name}")
            
            # SEO分析
            seo_metrics = self.seo_analyzer.analyze_seo_metrics(content, url)
            self.analysis_results['seo_metrics'].append(seo_metrics)
            self.logger.info(f"SEO分析完成，得分: {seo_metrics.seo_score}/100")
            
        except Exception as e:
            self.logger.error(f"分析页面内容时出错 {url}: {e}")
    
    async def start_crawling(self, start_url: str, competitor_name: str = ""):
        """
        开始爬取并分析
        
        Args:
            start_url: 起始URL
            competitor_name: 竞品名称
        """
        self.logger.info(f"开始爬取竞品网站: {start_url}")
        
        # 记录开始时间
        start_time = datetime.now()
        
        # 调用父类爬取方法
        await super().start_crawling(start_url)
        
        # 记录结束时间和统计信息
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # 更新爬取摘要
        self.analysis_results['crawl_summary'] = {
            'competitor_name': competitor_name or 'Unknown',
            'start_url': start_url,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration_seconds': duration,
            'pages_crawled': len(self.crawled_urls),
            'files_saved': self.saved_files,
            'images_downloaded': self.downloaded_images,
            'products_found': len(self.analysis_results['products']),
            'pages_analyzed': len(self.analysis_results['seo_metrics'])
        }
        
        self.logger.info(f"爬取完成! 用时: {duration:.1f}秒")
        self.logger.info(f"页面数: {len(self.crawled_urls)}, 产品数: {len(self.analysis_results['products'])}")
        
        # 生成分析报告
        if self.enable_analysis:
            await self._generate_analysis_report(competitor_name)
    
    async def _generate_analysis_report(self, competitor_name: str):
        """
        生成分析报告
        
        Args:
            competitor_name: 竞品名称
        """
        try:
            report_generator = CompetitorReportGenerator()
            
            # 生成报告
            report_data = {
                'summary': self.analysis_results['crawl_summary'],
                'products': [self.product_analyzer.to_dict(p) for p in self.analysis_results['products']],
                'seo_metrics': [self.seo_analyzer.to_dict(s) for s in self.analysis_results['seo_metrics']]
            }
            
            # 保存JSON报告
            await report_generator.save_json_report(report_data, competitor_name)
            
            # 生成Excel报告
            await report_generator.generate_excel_report(report_data, competitor_name)
            
            # 生成Markdown报告
            await report_generator.generate_markdown_report(report_data, competitor_name)
            
            self.logger.info("分析报告生成完成")
            
        except Exception as e:
            self.logger.error(f"生成报告时出错: {e}")

class CompetitorReportGenerator:
    """
    竞品分析报告生成器
    """
    
    def __init__(self):
        """
        初始化报告生成器
        """
        self.reports_dir = Path("reports")
        self.reports_dir.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
    
    async def save_json_report(self, data: Dict, competitor_name: str):
        """
        保存JSON格式报告
        
        Args:
            data: 报告数据
            competitor_name: 竞品名称
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{competitor_name}_{timestamp}_analysis.json"
        filepath = self.reports_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        self.logger.info(f"JSON报告已保存: {filepath}")
    
    async def generate_excel_report(self, data: Dict, competitor_name: str):
        """
        生成Excel格式报告
        
        Args:
            data: 报告数据
            competitor_name: 竞品名称
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{competitor_name}_{timestamp}_analysis.xlsx"
            filepath = self.reports_dir / filename
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # 爬取摘要
                summary_df = pd.DataFrame([data['summary']])
                summary_df.to_excel(writer, sheet_name='爬取摘要', index=False)
                
                # 产品信息
                if data['products']:
                    products_df = pd.DataFrame(data['products'])
                    products_df.to_excel(writer, sheet_name='产品信息', index=False)
                
                # SEO指标
                if data['seo_metrics']:
                    # 基础SEO指标
                    seo_basic = []
                    for metric in data['seo_metrics']:
                        basic_info = {
                            'URL': metric['url'],
                            '标题': metric['title_tag'],
                            'Meta描述': metric['meta_description'],
                            'H1数量': len(metric['h1_tags']),
                            'H2数量': len(metric['h2_tags']),
                            '词数': metric['word_count'],
                            '内链数': len(metric['internal_links']),
                            '外链数': len(metric['external_links']),
                            '图片数': len(metric['images_info']),
                            'SEO得分': metric['seo_score'],
                            '结构得分': metric['content_structure_score']
                        }
                        seo_basic.append(basic_info)
                    
                    seo_df = pd.DataFrame(seo_basic)
                    seo_df.to_excel(writer, sheet_name='SEO指标', index=False)
                    
                    # 关键词分析
                    keywords_data = []
                    for metric in data['seo_metrics']:
                        url = metric['url']
                        for word, count in metric['top_keywords'][:10]:
                            density = metric['keyword_density'].get(word, 0)
                            keywords_data.append({
                                'URL': url,
                                '关键词': word,
                                '出现次数': count,
                                '密度(%)': density
                            })
                    
                    if keywords_data:
                        keywords_df = pd.DataFrame(keywords_data)
                        keywords_df.to_excel(writer, sheet_name='关键词分析', index=False)
            
            self.logger.info(f"Excel报告已保存: {filepath}")
            
        except Exception as e:
            self.logger.error(f"生成Excel报告时出错: {e}")
    
    async def generate_markdown_report(self, data: Dict, competitor_name: str):
        """
        生成Markdown格式报告
        
        Args:
            data: 报告数据
            competitor_name: 竞品名称
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{competitor_name}_{timestamp}_analysis.md"
            filepath = self.reports_dir / filename
            
            # 生成Markdown内容
            md_content = self._generate_markdown_content(data, competitor_name)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            self.logger.info(f"Markdown报告已保存: {filepath}")
            
        except Exception as e:
            self.logger.error(f"生成Markdown报告时出错: {e}")
    
    def _generate_markdown_content(self, data: Dict, competitor_name: str) -> str:
        """
        生成Markdown报告内容
        
        Args:
            data: 报告数据
            competitor_name: 竞品名称
            
        Returns:
            str: Markdown内容
        """
        summary = data['summary']
        products = data['products']
        seo_metrics = data['seo_metrics']
        
        md_lines = [
            f"# {competitor_name} 竞品分析报告",
            "",
            f"**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**分析网站:** {summary['start_url']}",
            "",
            "## 📊 爬取摘要",
            "",
            f"- **竞品名称:** {summary['competitor_name']}",
            f"- **爬取时长:** {summary['duration_seconds']:.1f} 秒",
            f"- **页面数量:** {summary['pages_crawled']}",
            f"- **文件保存:** {summary['files_saved']}",
            f"- **图片下载:** {summary['images_downloaded']}",
            f"- **产品发现:** {summary['products_found']}",
            f"- **页面分析:** {summary['pages_analyzed']}",
            "",
        ]
        
        # 产品信息部分
        if products:
            md_lines.extend([
                "## 🛍️ 产品信息分析",
                "",
                f"共发现 **{len(products)}** 个产品：",
                ""
            ])
            
            for i, product in enumerate(products, 1):
                md_lines.extend([
                    f"### {i}. {product['name']}",
                    "",
                    f"- **价格:** {product['price']} {product['currency']}",
                    f"- **品牌:** {product['brand']}",
                    f"- **型号:** {product['model']}",
                    f"- **库存状态:** {product['availability']}",
                    f"- **页面链接:** {product['url']}",
                    ""
                ])
                
                if product['description']:
                    md_lines.extend([
                        f"**描述:** {product['description'][:200]}{'...' if len(product['description']) > 200 else ''}",
                        ""
                    ])
                
                if product['features']:
                    md_lines.append("**主要特性:**")
                    for feature in product['features'][:5]:
                        md_lines.append(f"- {feature}")
                    md_lines.append("")
        
        # SEO分析部分
        if seo_metrics:
            md_lines.extend([
                "## 🔍 SEO分析",
                "",
                f"共分析 **{len(seo_metrics)}** 个页面：",
                ""
            ])
            
            # SEO得分统计
            scores = [m['seo_score'] for m in seo_metrics]
            avg_score = sum(scores) / len(scores)
            max_score = max(scores)
            min_score = min(scores)
            
            md_lines.extend([
                "### SEO得分概览",
                "",
                f"- **平均得分:** {avg_score:.1f}/100",
                f"- **最高得分:** {max_score:.1f}/100",
                f"- **最低得分:** {min_score:.1f}/100",
                ""
            ])
            
            # 页面详情
            md_lines.extend([
                "### 页面SEO详情",
                "",
                "| 页面 | SEO得分 | 标题长度 | 词数 | H1数量 | 内链数 | 外链数 |",
                "|------|---------|----------|------|--------|--------|--------|"
            ])
            
            for metric in seo_metrics:
                title = metric['title_tag'][:30] + '...' if len(metric['title_tag']) > 30 else metric['title_tag']
                md_lines.append(
                    f"| {title} | {metric['seo_score']:.1f} | {len(metric['title_tag'])} | "
                    f"{metric['word_count']} | {len(metric['h1_tags'])} | "
                    f"{len(metric['internal_links'])} | {len(metric['external_links'])} |"
                )
            
            md_lines.append("")
            
            # 常见问题
            all_recommendations = []
            for metric in seo_metrics:
                all_recommendations.extend(metric['recommendations'])
            
            if all_recommendations:
                from collections import Counter
                common_issues = Counter(all_recommendations).most_common(5)
                
                md_lines.extend([
                    "### 常见SEO问题",
                    ""
                ])
                
                for issue, count in common_issues:
                    md_lines.append(f"- {issue} ({count}个页面)")
                
                md_lines.append("")
        
        # 关键词分析
        if seo_metrics:
            all_keywords = {}
            for metric in seo_metrics:
                for word, density in metric['keyword_density'].items():
                    if word in all_keywords:
                        all_keywords[word] += density
                    else:
                        all_keywords[word] = density
            
            # 获取top关键词
            top_keywords = sorted(all_keywords.items(), key=lambda x: x[1], reverse=True)[:15]
            
            if top_keywords:
                md_lines.extend([
                    "### 关键词分析",
                    "",
                    "| 关键词 | 总密度(%) |",
                    "|--------|----------|"
                ])
                
                for word, density in top_keywords:
                    md_lines.append(f"| {word} | {density:.2f} |")
                
                md_lines.append("")
        
        # 优化建议
        md_lines.extend([
            "## 💡 优化建议",
            "",
            "### 产品页面优化",
            "- 完善产品信息结构化数据",
            "- 优化产品图片Alt属性",
            "- 增加产品评价和评分",
            "- 完善产品规格参数",
            "",
            "### SEO优化建议",
            "- 优化页面标题长度（30-60字符）",
            "- 完善Meta描述（120-160字符）",
            "- 改善内容结构（H1-H6标签）",
            "- 增加内部链接建设",
            "- 优化关键词密度（1-3%）",
            "",
            "### 技术优化",
            "- 提升页面加载速度",
            "- 优化移动端体验",
            "- 实施结构化数据标记",
            "- 改善网站导航结构",
            "",
            "---",
            "",
            f"*报告由 Enhanced Crawler 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        ])
        
        return "\n".join(md_lines)

# 使用示例
async def analyze_competitor(competitor_url: str, competitor_name: str):
    """
    分析竞品网站
    
    Args:
        competitor_url: 竞品网站URL
        competitor_name: 竞品名称
    """
    # 创建增强版爬取器
    crawler = EnhancedCompetitorCrawler(max_depth=3, enable_analysis=True)
    
    # 开始爬取和分析
    await crawler.start_crawling(competitor_url, competitor_name)
    
    print(f"\n🎉 {competitor_name} 竞品分析完成!")
    print(f"📊 发现产品: {len(crawler.analysis_results['products'])}个")
    print(f"📈 分析页面: {len(crawler.analysis_results['seo_metrics'])}个")
    print(f"📁 报告保存在: reports/ 目录")

async def main():
    """
    主函数 - 演示如何使用增强版爬取器
    """
    print("🚀 增强版竞品分析工具")
    print("=" * 50)
    
    # 示例：分析竞品网站
    competitors = [
        {
            'name': '示例竞品A',
            'url': 'https://example-competitor-a.com'
        },
        # 可以添加更多竞品
    ]
    
    for competitor in competitors:
        print(f"\n📍 开始分析: {competitor['name']}")
        try:
            await analyze_competitor(competitor['url'], competitor['name'])
        except Exception as e:
            print(f"❌ 分析失败: {e}")
    
    print("\n✅ 所有竞品分析完成!")

if __name__ == "__main__":
    # 运行示例
    asyncio.run(main())