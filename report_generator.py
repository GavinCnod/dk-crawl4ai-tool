#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能报告生成器
功能：自动生成专业的竞品分析报告，支持多种格式和模板
作者：AI助手
"""

import json
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from loguru import logger
import re
from jinja2 import Template, Environment, FileSystemLoader
from urllib.parse import urlparse
import base64
from io import BytesIO
import matplotlib.pyplot as plt

@dataclass
class ReportConfig:
    """
    报告配置类
    """
    # 报告基本信息
    title: str = "竞品分析报告"
    subtitle: str = "基于AI智能分析的竞品研究报告"
    author: str = "智能竞品分析工具"
    company: str = "您的公司"
    
    # 报告格式
    output_formats: List[str] = None  # ['html', 'markdown', 'pdf', 'word']
    template_style: str = "professional"  # professional, modern, minimal
    include_charts: bool = True
    include_raw_data: bool = False
    
    # 报告内容
    include_executive_summary: bool = True
    include_methodology: bool = True
    include_recommendations: bool = True
    include_appendix: bool = True
    
    # 语言和本地化
    language: str = "zh-CN"
    currency: str = "CNY"
    date_format: str = "%Y年%m月%d日"
    
    def __post_init__(self):
        if self.output_formats is None:
            self.output_formats = ['html', 'markdown']

@dataclass
class CompetitorInsight:
    """
    竞品洞察类
    """
    competitor_name: str
    domain: str
    
    # 核心指标
    overall_score: float
    seo_score: float
    performance_score: float
    security_score: float
    tech_score: float
    
    # 关键发现
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    
    # 技术特点
    tech_highlights: List[str]
    performance_issues: List[str]
    seo_issues: List[str]
    
    # 产品信息
    product_count: int = 0
    price_range: str = ""
    main_categories: List[str] = None
    
    def __post_init__(self):
        if self.main_categories is None:
            self.main_categories = []

class IntelligentReportGenerator:
    """
    智能报告生成器
    """
    
    def __init__(self, config: ReportConfig = None):
        """
        初始化报告生成器
        
        Args:
            config: 报告配置
        """
        self.config = config or ReportConfig()
        self.logger = logger
        
        # 创建输出目录
        self.output_dir = Path("reports")
        self.output_dir.mkdir(exist_ok=True)
        
        # 创建模板目录
        self.template_dir = Path("templates")
        self.template_dir.mkdir(exist_ok=True)
        
        # 初始化模板引擎
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=True
        )
        
        # 创建默认模板
        self._create_default_templates()
    
    def generate_comprehensive_report(self, analysis_results: List[Dict[str, Any]], 
                                    chart_paths: List[str] = None) -> Dict[str, str]:
        """
        生成综合分析报告
        
        Args:
            analysis_results: 分析结果列表
            chart_paths: 图表文件路径列表
            
        Returns:
            Dict[str, str]: 生成的报告文件路径字典
        """
        self.logger.info("开始生成综合分析报告...")
        
        # 分析数据并生成洞察
        insights = self._analyze_competitors(analysis_results)
        
        # 生成报告数据
        report_data = self._prepare_report_data(insights, analysis_results, chart_paths)
        
        # 生成不同格式的报告
        generated_files = {}
        
        for output_format in self.config.output_formats:
            try:
                if output_format == 'html':
                    file_path = self._generate_html_report(report_data)
                elif output_format == 'markdown':
                    file_path = self._generate_markdown_report(report_data)
                elif output_format == 'pdf':
                    file_path = self._generate_pdf_report(report_data)
                elif output_format == 'word':
                    file_path = self._generate_word_report(report_data)
                else:
                    self.logger.warning(f"不支持的输出格式: {output_format}")
                    continue
                
                generated_files[output_format] = file_path
                self.logger.info(f"{output_format.upper()}报告已生成: {file_path}")
                
            except Exception as e:
                self.logger.error(f"生成{output_format}报告失败: {e}")
        
        return generated_files
    
    def _analyze_competitors(self, analysis_results: List[Dict[str, Any]]) -> List[CompetitorInsight]:
        """
        分析竞品数据并生成洞察
        
        Args:
            analysis_results: 分析结果列表
            
        Returns:
            List[CompetitorInsight]: 竞品洞察列表
        """
        insights = []
        
        for result in analysis_results:
            try:
                insight = self._generate_competitor_insight(result)
                insights.append(insight)
            except Exception as e:
                self.logger.error(f"分析竞品数据失败: {e}")
                continue
        
        return insights
    
    def _generate_competitor_insight(self, analysis_result: Dict[str, Any]) -> CompetitorInsight:
        """
        为单个竞品生成洞察
        
        Args:
            analysis_result: 单个竞品的分析结果
            
        Returns:
            CompetitorInsight: 竞品洞察
        """
        url = analysis_result.get('url', '')
        domain = urlparse(url).netloc
        competitor_name = domain.replace('www.', '').replace('.com', '').replace('.cn', '')
        
        # 计算各项得分
        seo_data = analysis_result.get('seo_analysis', {})
        seo_score = seo_data.get('seo_score', 0)
        
        performance_data = analysis_result.get('performance_metrics', {})
        load_time = performance_data.get('page_load_time', 10)
        performance_score = max(0, 100 - (load_time * 20))
        
        security_data = analysis_result.get('security_analysis', {})
        security_headers = security_data.get('security_headers', {})
        security_score = security_headers.get('security_score', 0)
        
        tech_data = analysis_result.get('tech_stack', {})
        tech_score = self._calculate_tech_score(tech_data)
        
        overall_score = (seo_score + performance_score + security_score + tech_score) / 4
        
        # 分析优势和劣势
        strengths, weaknesses = self._analyze_swot(analysis_result)
        opportunities, threats = self._analyze_market_position(analysis_result)
        
        # 技术亮点和问题
        tech_highlights = self._identify_tech_highlights(tech_data)
        performance_issues = self._identify_performance_issues(performance_data)
        seo_issues = self._identify_seo_issues(seo_data)
        
        # 产品信息
        product_data = analysis_result.get('product_analysis', {})
        products = product_data.get('products', [])
        product_count = len(products)
        price_range = self._calculate_price_range(products)
        main_categories = self._extract_main_categories(products)
        
        return CompetitorInsight(
            competitor_name=competitor_name,
            domain=domain,
            overall_score=overall_score,
            seo_score=seo_score,
            performance_score=performance_score,
            security_score=security_score,
            tech_score=tech_score,
            strengths=strengths,
            weaknesses=weaknesses,
            opportunities=opportunities,
            threats=threats,
            tech_highlights=tech_highlights,
            performance_issues=performance_issues,
            seo_issues=seo_issues,
            product_count=product_count,
            price_range=price_range,
            main_categories=main_categories
        )
    
    def _analyze_swot(self, analysis_result: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        """
        SWOT分析 - 优势和劣势
        
        Args:
            analysis_result: 分析结果
            
        Returns:
            Tuple[List[str], List[str]]: 优势和劣势列表
        """
        strengths = []
        weaknesses = []
        
        # SEO分析
        seo_data = analysis_result.get('seo_analysis', {})
        seo_score = seo_data.get('seo_score', 0)
        
        if seo_score >= 80:
            strengths.append("SEO优化程度高，搜索引擎友好")
        elif seo_score <= 50:
            weaknesses.append("SEO优化不足，搜索排名可能较低")
        
        # 性能分析
        performance_data = analysis_result.get('performance_metrics', {})
        load_time = performance_data.get('page_load_time', 0)
        
        if load_time <= 2:
            strengths.append("页面加载速度快，用户体验良好")
        elif load_time >= 5:
            weaknesses.append("页面加载速度慢，可能影响用户体验")
        
        # 安全性分析
        security_data = analysis_result.get('security_analysis', {})
        security_score = security_data.get('security_headers', {}).get('security_score', 0)
        ssl_info = security_data.get('ssl_certificate', {})
        
        if security_score >= 70 and ssl_info.get('has_ssl'):
            strengths.append("安全配置完善，用户数据保护良好")
        elif security_score <= 40 or not ssl_info.get('has_ssl'):
            weaknesses.append("安全配置不足，存在安全风险")
        
        # 技术栈分析
        tech_data = analysis_result.get('tech_stack', {})
        frontend_frameworks = tech_data.get('frontend_frameworks', [])
        cdn_services = tech_data.get('cdn_services', [])
        
        modern_frameworks = ['React', 'Vue.js', 'Angular']
        if any(fw in frontend_frameworks for fw in modern_frameworks):
            strengths.append("采用现代前端技术，开发效率高")
        
        if cdn_services:
            strengths.append("使用CDN服务，全球访问速度优化")
        else:
            weaknesses.append("未使用CDN，可能影响全球用户访问速度")
        
        return strengths, weaknesses
    
    def _analyze_market_position(self, analysis_result: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        """
        市场定位分析 - 机会和威胁
        
        Args:
            analysis_result: 分析结果
            
        Returns:
            Tuple[List[str], List[str]]: 机会和威胁列表
        """
        opportunities = []
        threats = []
        
        # 基于技术栈分析机会
        tech_data = analysis_result.get('tech_stack', {})
        analytics_tools = tech_data.get('analytics_tools', [])
        
        if not analytics_tools:
            opportunities.append("可以增加数据分析工具，提升运营决策能力")
        
        # 基于SEO分析机会
        seo_data = analysis_result.get('seo_analysis', {})
        seo_issues = seo_data.get('issues', [])
        
        if seo_issues:
            opportunities.append("存在SEO优化空间，可以提升搜索排名")
        
        # 基于性能分析威胁
        performance_data = analysis_result.get('performance_metrics', {})
        load_time = performance_data.get('page_load_time', 0)
        
        if load_time > 3:
            threats.append("页面加载速度可能导致用户流失")
        
        # 基于安全性分析威胁
        security_data = analysis_result.get('security_analysis', {})
        ssl_info = security_data.get('ssl_certificate', {})
        
        if not ssl_info.get('has_ssl'):
            threats.append("缺乏HTTPS可能影响用户信任和搜索排名")
        
        return opportunities, threats
    
    def _identify_tech_highlights(self, tech_data: Dict[str, Any]) -> List[str]:
        """
        识别技术亮点
        
        Args:
            tech_data: 技术栈数据
            
        Returns:
            List[str]: 技术亮点列表
        """
        highlights = []
        
        # 前端技术
        frontend_frameworks = tech_data.get('frontend_frameworks', [])
        modern_frontend = ['React', 'Vue.js', 'Angular', 'Svelte']
        
        for fw in frontend_frameworks:
            if fw in modern_frontend:
                highlights.append(f"使用{fw}现代前端框架")
        
        # 后端技术
        backend_frameworks = tech_data.get('backend_frameworks', [])
        for fw in backend_frameworks:
            highlights.append(f"后端采用{fw}框架")
        
        # CDN和云服务
        cdn_services = tech_data.get('cdn_services', [])
        for cdn in cdn_services:
            highlights.append(f"使用{cdn} CDN服务")
        
        # 分析工具
        analytics_tools = tech_data.get('analytics_tools', [])
        for tool in analytics_tools:
            highlights.append(f"集成{tool}数据分析")
        
        return highlights
    
    def _identify_performance_issues(self, performance_data: Dict[str, Any]) -> List[str]:
        """
        识别性能问题
        
        Args:
            performance_data: 性能数据
            
        Returns:
            List[str]: 性能问题列表
        """
        issues = []
        
        load_time = performance_data.get('page_load_time', 0)
        if load_time > 3:
            issues.append(f"页面加载时间过长({load_time:.2f}秒)")
        
        total_requests = performance_data.get('total_requests', 0)
        if total_requests > 50:
            issues.append(f"HTTP请求数量过多({total_requests}个)")
        
        page_size = performance_data.get('total_page_size', 0)
        if page_size > 2 * 1024 * 1024:  # 2MB
            issues.append(f"页面总大小过大({page_size/1024/1024:.1f}MB)")
        
        return issues
    
    def _identify_seo_issues(self, seo_data: Dict[str, Any]) -> List[str]:
        """
        识别SEO问题
        
        Args:
            seo_data: SEO数据
            
        Returns:
            List[str]: SEO问题列表
        """
        issues = []
        
        # 检查基本SEO元素
        if not seo_data.get('title'):
            issues.append("缺少页面标题")
        
        if not seo_data.get('meta_description'):
            issues.append("缺少Meta描述")
        
        # 检查标题结构
        headings = seo_data.get('headings', {})
        if not headings.get('h1'):
            issues.append("缺少H1标题")
        
        # 检查图片优化
        images = seo_data.get('images', [])
        images_without_alt = [img for img in images if not img.get('alt')]
        if images_without_alt:
            issues.append(f"{len(images_without_alt)}张图片缺少alt属性")
        
        return issues
    
    def _calculate_price_range(self, products: List[Dict[str, Any]]) -> str:
        """
        计算价格区间
        
        Args:
            products: 产品列表
            
        Returns:
            str: 价格区间描述
        """
        if not products:
            return "暂无产品数据"
        
        prices = []
        for product in products:
            price_str = product.get('price', '0')
            # 提取价格数字
            price_match = re.search(r'[\d,]+\.?\d*', str(price_str).replace(',', ''))
            if price_match:
                try:
                    price = float(price_match.group())
                    prices.append(price)
                except ValueError:
                    continue
        
        if not prices:
            return "价格信息不完整"
        
        min_price = min(prices)
        max_price = max(prices)
        
        if min_price == max_price:
            return f"¥{min_price:.0f}"
        else:
            return f"¥{min_price:.0f} - ¥{max_price:.0f}"
    
    def _extract_main_categories(self, products: List[Dict[str, Any]]) -> List[str]:
        """
        提取主要产品类别
        
        Args:
            products: 产品列表
            
        Returns:
            List[str]: 主要类别列表
        """
        categories = []
        for product in products:
            category = product.get('category', '')
            if category and category not in categories:
                categories.append(category)
        
        return categories[:5]  # 返回前5个类别
    
    def _calculate_tech_score(self, tech_data: Dict[str, Any]) -> int:
        """
        计算技术现代化得分
        
        Args:
            tech_data: 技术栈数据
            
        Returns:
            int: 技术得分 (0-100)
        """
        score = 0
        
        # 现代前端框架
        modern_frontend = ['React', 'Vue.js', 'Angular', 'Svelte']
        frontend_frameworks = tech_data.get('frontend_frameworks', [])
        if any(fw in frontend_frameworks for fw in modern_frontend):
            score += 20
        
        # 现代后端框架
        modern_backend = ['Django', 'Flask', 'Express.js', 'Spring Boot', 'Laravel']
        backend_frameworks = tech_data.get('backend_frameworks', [])
        if any(fw in backend_frameworks for fw in modern_backend):
            score += 20
        
        # CDN使用
        cdn_services = tech_data.get('cdn_services', [])
        if cdn_services:
            score += 15
        
        # 现代Web服务器
        modern_servers = ['Nginx', 'Apache']
        web_servers = tech_data.get('web_servers', [])
        if any(server in web_servers for server in modern_servers):
            score += 10
        
        # JavaScript库丰富度
        js_libraries = tech_data.get('javascript_libraries', [])
        if len(js_libraries) >= 3:
            score += 15
        elif len(js_libraries) >= 1:
            score += 10
        
        # CSS框架
        css_frameworks = tech_data.get('css_frameworks', [])
        if css_frameworks:
            score += 10
        
        # 分析工具
        analytics_tools = tech_data.get('analytics_tools', [])
        if analytics_tools:
            score += 10
        
        return min(score, 100)
    
    def _prepare_report_data(self, insights: List[CompetitorInsight], 
                           analysis_results: List[Dict[str, Any]], 
                           chart_paths: List[str] = None) -> Dict[str, Any]:
        """
        准备报告数据
        
        Args:
            insights: 竞品洞察列表
            analysis_results: 原始分析结果
            chart_paths: 图表路径列表
            
        Returns:
            Dict[str, Any]: 报告数据
        """
        # 生成执行摘要
        executive_summary = self._generate_executive_summary(insights)
        
        # 生成关键发现
        key_findings = self._generate_key_findings(insights)
        
        # 生成建议
        recommendations = self._generate_recommendations(insights)
        
        # 准备图表数据
        charts_data = []
        if chart_paths:
            for chart_path in chart_paths:
                try:
                    with open(chart_path, 'rb') as f:
                        chart_data = base64.b64encode(f.read()).decode()
                    
                    charts_data.append({
                        'name': Path(chart_path).stem,
                        'path': chart_path,
                        'data': chart_data,
                        'format': Path(chart_path).suffix[1:]
                    })
                except Exception as e:
                    self.logger.warning(f"无法读取图表文件 {chart_path}: {e}")
        
        return {
            'config': asdict(self.config),
            'metadata': {
                'generated_at': datetime.now(),
                'total_competitors': len(insights),
                'analysis_date': datetime.now().strftime(self.config.date_format)
            },
            'executive_summary': executive_summary,
            'key_findings': key_findings,
            'insights': [asdict(insight) for insight in insights],
            'recommendations': recommendations,
            'charts': charts_data,
            'raw_data': analysis_results if self.config.include_raw_data else None
        }
    
    def _generate_executive_summary(self, insights: List[CompetitorInsight]) -> Dict[str, Any]:
        """
        生成执行摘要
        
        Args:
            insights: 竞品洞察列表
            
        Returns:
            Dict[str, Any]: 执行摘要
        """
        if not insights:
            return {"content": "暂无竞品数据可供分析。"}
        
        # 计算平均得分
        avg_overall = sum(i.overall_score for i in insights) / len(insights)
        avg_seo = sum(i.seo_score for i in insights) / len(insights)
        avg_performance = sum(i.performance_score for i in insights) / len(insights)
        avg_security = sum(i.security_score for i in insights) / len(insights)
        avg_tech = sum(i.tech_score for i in insights) / len(insights)
        
        # 找出最佳和最差竞品
        best_competitor = max(insights, key=lambda x: x.overall_score)
        worst_competitor = min(insights, key=lambda x: x.overall_score)
        
        # 统计产品信息
        total_products = sum(i.product_count for i in insights)
        
        summary_content = f"""
本次分析共涵盖{len(insights)}个竞品网站，通过AI智能分析技术对其SEO表现、网站性能、安全配置和技术架构进行了全面评估。

**核心发现：**
- 竞品平均综合得分：{avg_overall:.1f}/100
- SEO平均得分：{avg_seo:.1f}/100
- 性能平均得分：{avg_performance:.1f}/100
- 安全平均得分：{avg_security:.1f}/100
- 技术现代化得分：{avg_tech:.1f}/100

**竞品表现：**
- 表现最佳：{best_competitor.competitor_name}（综合得分：{best_competitor.overall_score:.1f}）
- 有待提升：{worst_competitor.competitor_name}（综合得分：{worst_competitor.overall_score:.1f}）
- 共发现产品：{total_products}个

**市场洞察：**
通过对比分析发现，领先竞品在技术架构现代化、SEO优化和用户体验方面投入较大，
而部分竞品在网站性能和安全配置方面存在明显短板，为我们提供了差异化竞争的机会。
"""
        
        return {
            "content": summary_content,
            "metrics": {
                "avg_overall_score": avg_overall,
                "avg_seo_score": avg_seo,
                "avg_performance_score": avg_performance,
                "avg_security_score": avg_security,
                "avg_tech_score": avg_tech,
                "best_competitor": best_competitor.competitor_name,
                "worst_competitor": worst_competitor.competitor_name,
                "total_products": total_products
            }
        }
    
    def _generate_key_findings(self, insights: List[CompetitorInsight]) -> List[Dict[str, Any]]:
        """
        生成关键发现
        
        Args:
            insights: 竞品洞察列表
            
        Returns:
            List[Dict[str, Any]]: 关键发现列表
        """
        findings = []
        
        # 技术趋势发现
        all_frontend_frameworks = []
        all_backend_frameworks = []
        
        for insight in insights:
            all_frontend_frameworks.extend(insight.tech_highlights)
        
        # 统计最常用的技术
        tech_usage = {}
        for highlight in all_frontend_frameworks:
            for tech in ['React', 'Vue.js', 'Angular', 'Django', 'Flask', 'Express.js']:
                if tech in highlight:
                    tech_usage[tech] = tech_usage.get(tech, 0) + 1
        
        if tech_usage:
            most_popular_tech = max(tech_usage, key=tech_usage.get)
            findings.append({
                "category": "技术趋势",
                "title": f"{most_popular_tech}是最受欢迎的技术选择",
                "description": f"在分析的竞品中，{tech_usage[most_popular_tech]}个网站使用了{most_popular_tech}技术",
                "impact": "high"
            })
        
        # 性能发现
        high_performance_count = sum(1 for i in insights if i.performance_score >= 80)
        if high_performance_count > 0:
            findings.append({
                "category": "网站性能",
                "title": f"{high_performance_count}个竞品具有优秀的网站性能",
                "description": "这些网站在页面加载速度和用户体验方面表现突出",
                "impact": "medium"
            })
        
        # SEO发现
        high_seo_count = sum(1 for i in insights if i.seo_score >= 80)
        findings.append({
            "category": "SEO优化",
            "title": f"{high_seo_count}个竞品SEO优化程度较高",
            "description": "这表明竞品对搜索引擎营销的重视程度",
            "impact": "high"
        })
        
        # 安全发现
        low_security_count = sum(1 for i in insights if i.security_score < 60)
        if low_security_count > 0:
            findings.append({
                "category": "网站安全",
                "title": f"{low_security_count}个竞品存在安全配置不足",
                "description": "这为我们在安全性方面建立竞争优势提供了机会",
                "impact": "medium"
            })
        
        return findings
    
    def _generate_recommendations(self, insights: List[CompetitorInsight]) -> List[Dict[str, Any]]:
        """
        生成建议
        
        Args:
            insights: 竞品洞察列表
            
        Returns:
            List[Dict[str, Any]]: 建议列表
        """
        recommendations = []
        
        # 基于竞品分析的通用建议
        avg_seo = sum(i.seo_score for i in insights) / len(insights) if insights else 0
        avg_performance = sum(i.performance_score for i in insights) / len(insights) if insights else 0
        avg_security = sum(i.security_score for i in insights) / len(insights) if insights else 0
        
        # SEO建议
        if avg_seo < 70:
            recommendations.append({
                "category": "SEO优化",
                "priority": "high",
                "title": "加强SEO优化策略",
                "description": "竞品SEO平均得分较低，我们有机会通过优质的SEO策略获得搜索引擎优势",
                "actions": [
                    "完善页面标题和Meta描述",
                    "优化网站结构和内链建设",
                    "提高内容质量和关键词密度",
                    "增加高质量外链"
                ]
            })
        
        # 性能建议
        if avg_performance < 70:
            recommendations.append({
                "category": "网站性能",
                "priority": "high",
                "title": "优化网站性能表现",
                "description": "通过性能优化提升用户体验，在竞品中建立优势",
                "actions": [
                    "启用CDN加速服务",
                    "压缩和优化图片资源",
                    "减少HTTP请求数量",
                    "使用浏览器缓存策略"
                ]
            })
        
        # 安全建议
        if avg_security < 70:
            recommendations.append({
                "category": "网站安全",
                "priority": "medium",
                "title": "强化网站安全配置",
                "description": "通过完善的安全配置建立用户信任，提升品牌形象",
                "actions": [
                    "启用HTTPS和HSTS",
                    "配置安全响应头",
                    "实施内容安全策略(CSP)",
                    "定期安全审计和漏洞扫描"
                ]
            })
        
        # 技术创新建议
        modern_tech_count = sum(1 for i in insights if i.tech_score >= 80)
        if modern_tech_count < len(insights) * 0.5:
            recommendations.append({
                "category": "技术创新",
                "priority": "medium",
                "title": "采用现代化技术栈",
                "description": "通过技术创新提升开发效率和用户体验",
                "actions": [
                    "评估现代前端框架(React/Vue.js)",
                    "考虑微服务架构",
                    "集成数据分析工具",
                    "实施自动化部署流程"
                ]
            })
        
        # 差异化竞争建议
        recommendations.append({
            "category": "差异化策略",
            "priority": "high",
            "title": "制定差异化竞争策略",
            "description": "基于竞品分析结果，在薄弱环节建立竞争优势",
            "actions": [
                "识别竞品共同薄弱点",
                "在用户体验方面超越竞品",
                "提供独特的产品功能",
                "建立品牌差异化定位"
            ]
        })
        
        return recommendations
    
    def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """
        生成HTML格式报告
        
        Args:
            report_data: 报告数据
            
        Returns:
            str: HTML文件路径
        """
        template_content = self._get_html_template()
        template = Template(template_content)
        
        html_content = template.render(**report_data)
        
        # 保存HTML文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        html_path = self.output_dir / f"competitor_analysis_report_{timestamp}.html"
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(html_path)
    
    def _generate_markdown_report(self, report_data: Dict[str, Any]) -> str:
        """
        生成Markdown格式报告
        
        Args:
            report_data: 报告数据
            
        Returns:
            str: Markdown文件路径
        """
        template_content = self._get_markdown_template()
        template = Template(template_content)
        
        markdown_content = template.render(**report_data)
        
        # 保存Markdown文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        md_path = self.output_dir / f"competitor_analysis_report_{timestamp}.md"
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return str(md_path)
    
    def _generate_pdf_report(self, report_data: Dict[str, Any]) -> str:
        """
        生成PDF格式报告
        
        Args:
            report_data: 报告数据
            
        Returns:
            str: PDF文件路径
        """
        # 首先生成HTML
        html_content = self._get_html_template()
        template = Template(html_content)
        rendered_html = template.render(**report_data)
        
        # 转换为PDF（需要安装wkhtmltopdf或使用其他PDF生成库）
        try:
            import pdfkit
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            pdf_path = self.output_dir / f"competitor_analysis_report_{timestamp}.pdf"
            
            # PDF选项
            options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'no-outline': None
            }
            
            pdfkit.from_string(rendered_html, str(pdf_path), options=options)
            return str(pdf_path)
            
        except ImportError:
            self.logger.warning("pdfkit未安装，无法生成PDF报告")
            return ""
        except Exception as e:
            self.logger.error(f"生成PDF报告失败: {e}")
            return ""
    
    def _generate_word_report(self, report_data: Dict[str, Any]) -> str:
        """
        生成Word格式报告
        
        Args:
            report_data: 报告数据
            
        Returns:
            str: Word文件路径
        """
        try:
            from docx import Document
            from docx.shared import Inches
            
            doc = Document()
            
            # 添加标题
            title = doc.add_heading(self.config.title, 0)
            title.alignment = 1  # 居中
            
            # 添加副标题
            doc.add_heading(self.config.subtitle, level=1)
            
            # 添加执行摘要
            doc.add_heading('执行摘要', level=1)
            doc.add_paragraph(report_data['executive_summary']['content'])
            
            # 添加关键发现
            doc.add_heading('关键发现', level=1)
            for finding in report_data['key_findings']:
                doc.add_heading(finding['title'], level=2)
                doc.add_paragraph(finding['description'])
            
            # 添加竞品分析
            doc.add_heading('竞品详细分析', level=1)
            for insight in report_data['insights']:
                doc.add_heading(f"{insight['competitor_name']} 分析", level=2)
                
                # 基本信息
                p = doc.add_paragraph()
                p.add_run('域名: ').bold = True
                p.add_run(insight['domain'])
                
                p = doc.add_paragraph()
                p.add_run('综合得分: ').bold = True
                p.add_run(f"{insight['overall_score']:.1f}/100")
                
                # 优势
                if insight['strengths']:
                    doc.add_heading('优势', level=3)
                    for strength in insight['strengths']:
                        doc.add_paragraph(strength, style='List Bullet')
                
                # 劣势
                if insight['weaknesses']:
                    doc.add_heading('劣势', level=3)
                    for weakness in insight['weaknesses']:
                        doc.add_paragraph(weakness, style='List Bullet')
            
            # 添加建议
            doc.add_heading('优化建议', level=1)
            for rec in report_data['recommendations']:
                doc.add_heading(rec['title'], level=2)
                doc.add_paragraph(rec['description'])
                
                if rec.get('actions'):
                    doc.add_paragraph('具体行动:')
                    for action in rec['actions']:
                        doc.add_paragraph(action, style='List Bullet')
            
            # 保存Word文件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            word_path = self.output_dir / f"competitor_analysis_report_{timestamp}.docx"
            doc.save(str(word_path))
            
            return str(word_path)
            
        except ImportError:
            self.logger.warning("python-docx未安装，无法生成Word报告")
            return ""
        except Exception as e:
            self.logger.error(f"生成Word报告失败: {e}")
            return ""
    
    def _create_default_templates(self):
        """
        创建默认模板文件
        """
        # HTML模板
        html_template_path = self.template_dir / "report_template.html"
        if not html_template_path.exists():
            with open(html_template_path, 'w', encoding='utf-8') as f:
                f.write(self._get_html_template())
        
        # Markdown模板
        md_template_path = self.template_dir / "report_template.md"
        if not md_template_path.exists():
            with open(md_template_path, 'w', encoding='utf-8') as f:
                f.write(self._get_markdown_template())
    
    def _get_html_template(self) -> str:
        """
        获取HTML模板内容
        
        Returns:
            str: HTML模板内容
        """
        return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ config.title }}</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }
        .container {
            background-color: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .header {
            text-align: center;
            margin-bottom: 40px;
            border-bottom: 3px solid #007bff;
            padding-bottom: 20px;
        }
        .header h1 {
            color: #007bff;
            margin-bottom: 10px;
            font-size: 2.5em;
        }
        .header h2 {
            color: #6c757d;
            font-weight: 300;
            margin-bottom: 20px;
        }
        .metadata {
            background-color: #e9ecef;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 30px;
        }
        .section {
            margin-bottom: 40px;
        }
        .section h2 {
            color: #007bff;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .section h3 {
            color: #495057;
            margin-top: 25px;
            margin-bottom: 15px;
        }
        .competitor-card {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
        }
        .competitor-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .competitor-name {
            font-size: 1.3em;
            font-weight: bold;
            color: #007bff;
        }
        .score-badge {
            background-color: #007bff;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
        }
        .score-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .score-item {
            text-align: center;
            padding: 15px;
            background-color: white;
            border-radius: 5px;
            border: 1px solid #dee2e6;
        }
        .score-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #007bff;
        }
        .score-label {
            font-size: 0.9em;
            color: #6c757d;
            margin-top: 5px;
        }
        .swot-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .swot-section {
            padding: 15px;
            border-radius: 5px;
        }
        .strengths { background-color: #d4edda; border-left: 4px solid #28a745; }
        .weaknesses { background-color: #f8d7da; border-left: 4px solid #dc3545; }
        .opportunities { background-color: #d1ecf1; border-left: 4px solid #17a2b8; }
        .threats { background-color: #fff3cd; border-left: 4px solid #ffc107; }
        .swot-title {
            font-weight: bold;
            margin-bottom: 10px;
        }
        .recommendation-card {
            background-color: #fff;
            border: 1px solid #dee2e6;
            border-left: 4px solid #007bff;
            border-radius: 5px;
            padding: 20px;
            margin-bottom: 15px;
        }
        .priority-high { border-left-color: #dc3545; }
        .priority-medium { border-left-color: #ffc107; }
        .priority-low { border-left-color: #28a745; }
        .chart-container {
            text-align: center;
            margin: 20px 0;
        }
        .chart-image {
            max-width: 100%;
            height: auto;
            border: 1px solid #dee2e6;
            border-radius: 5px;
        }
        .finding-card {
            background-color: #f8f9fa;
            border-left: 4px solid #007bff;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 0 5px 5px 0;
        }
        .finding-title {
            font-weight: bold;
            color: #007bff;
            margin-bottom: 5px;
        }
        .finding-category {
            font-size: 0.9em;
            color: #6c757d;
            margin-bottom: 10px;
        }
        ul {
            padding-left: 20px;
        }
        li {
            margin-bottom: 5px;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #dee2e6;
            color: #6c757d;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ config.title }}</h1>
            <h2>{{ config.subtitle }}</h2>
            <div class="metadata">
                <strong>生成时间:</strong> {{ metadata.analysis_date }} | 
                <strong>分析竞品:</strong> {{ metadata.total_competitors }}个 | 
                <strong>生成工具:</strong> {{ config.author }}
            </div>
        </div>

        {% if config.include_executive_summary %}
        <div class="section">
            <h2>📊 执行摘要</h2>
            <div style="background-color: #e3f2fd; padding: 20px; border-radius: 5px; border-left: 4px solid #2196f3;">
                {{ executive_summary.content | replace('\n', '<br>') }}
            </div>
        </div>
        {% endif %}

        <div class="section">
            <h2>🔍 关键发现</h2>
            {% for finding in key_findings %}
            <div class="finding-card">
                <div class="finding-category">{{ finding.category }}</div>
                <div class="finding-title">{{ finding.title }}</div>
                <div>{{ finding.description }}</div>
            </div>
            {% endfor %}
        </div>

        <div class="section">
            <h2>🏢 竞品详细分析</h2>
            {% for insight in insights %}
            <div class="competitor-card">
                <div class="competitor-header">
                    <div class="competitor-name">{{ insight.competitor_name }}</div>
                    <div class="score-badge">综合得分: {{ "%.1f" | format(insight.overall_score) }}</div>
                </div>
                
                <div class="score-grid">
                    <div class="score-item">
                        <div class="score-value">{{ "%.0f" | format(insight.seo_score) }}</div>
                        <div class="score-label">SEO得分</div>
                    </div>
                    <div class="score-item">
                        <div class="score-value">{{ "%.0f" | format(insight.performance_score) }}</div>
                        <div class="score-label">性能得分</div>
                    </div>
                    <div class="score-item">
                        <div class="score-value">{{ "%.0f" | format(insight.security_score) }}</div>
                        <div class="score-label">安全得分</div>
                    </div>
                    <div class="score-item">
                        <div class="score-value">{{ "%.0f" | format(insight.tech_score) }}</div>
                        <div class="score-label">技术得分</div>
                    </div>
                </div>

                <div class="swot-grid">
                    <div class="swot-section strengths">
                        <div class="swot-title">💪 优势</div>
                        <ul>
                            {% for strength in insight.strengths %}
                            <li>{{ strength }}</li>
                            {% endfor %}
                        </ul>
                    </div>
                    <div class="swot-section weaknesses">
                        <div class="swot-title">⚠️ 劣势</div>
                        <ul>
                            {% for weakness in insight.weaknesses %}
                            <li>{{ weakness }}</li>
                            {% endfor %}
                        </ul>
                    </div>
                </div>

                {% if insight.tech_highlights %}
                <h4>🔧 技术亮点</h4>
                <ul>
                    {% for highlight in insight.tech_highlights %}
                    <li>{{ highlight }}</li>
                    {% endfor %}
                </ul>
                {% endif %}

                {% if insight.product_count > 0 %}
                <h4>🛍️ 产品信息</h4>
                <p><strong>产品数量:</strong> {{ insight.product_count }}个 | <strong>价格区间:</strong> {{ insight.price_range }}</p>
                {% if insight.main_categories %}
                <p><strong>主要类别:</strong> {{ insight.main_categories | join(', ') }}</p>
                {% endif %}
                {% endif %}
            </div>
            {% endfor %}
        </div>

        {% if config.include_recommendations %}
        <div class="section">
            <h2>💡 优化建议</h2>
            {% for rec in recommendations %}
            <div class="recommendation-card priority-{{ rec.priority }}">
                <h3>{{ rec.title }}</h3>
                <p><strong>类别:</strong> {{ rec.category }} | <strong>优先级:</strong> {{ rec.priority }}</p>
                <p>{{ rec.description }}</p>
                {% if rec.actions %}
                <h4>具体行动:</h4>
                <ul>
                    {% for action in rec.actions %}
                    <li>{{ action }}</li>
                    {% endfor %}
                </ul>
                {% endif %}
            </div>
            {% endfor %}
        </div>
        {% endif %}

        {% if config.include_charts and charts %}
        <div class="section">
            <h2>📈 数据可视化</h2>
            {% for chart in charts %}
            <div class="chart-container">
                <h3>{{ chart.name }}</h3>
                <img src="data:image/{{ chart.format }};base64,{{ chart.data }}" alt="{{ chart.name }}" class="chart-image">
            </div>
            {% endfor %}
        </div>
        {% endif %}

        <div class="footer">
            <p>本报告由 {{ config.author }} 自动生成 | 生成时间: {{ metadata.generated_at.strftime('%Y年%m月%d日 %H:%M:%S') }}</p>
            <p>数据仅供参考，具体决策请结合实际业务情况</p>
        </div>
    </div>
</body>
</html>
"""
    
    def _get_markdown_template(self) -> str:
        """
        获取Markdown模板内容
        
        Returns:
            str: Markdown模板内容
        """
        return """
# {{ config.title }}

> {{ config.subtitle }}

**生成时间:** {{ metadata.analysis_date }}  
**分析竞品:** {{ metadata.total_competitors }}个  
**生成工具:** {{ config.author }}  

---

{% if config.include_executive_summary %}
## 📊 执行摘要

{{ executive_summary.content }}

{% endif %}
## 🔍 关键发现

{% for finding in key_findings %}
### {{ finding.title }}

**类别:** {{ finding.category }}  
**影响程度:** {{ finding.impact }}  

{{ finding.description }}

{% endfor %}

## 🏢 竞品详细分析

{% for insight in insights %}
### {{ insight.competitor_name }}

**域名:** {{ insight.domain }}  
**综合得分:** {{ "%.1f" | format(insight.overall_score) }}/100  

#### 📈 各项得分

| 指标 | 得分 |
|------|------|
| SEO得分 | {{ "%.0f" | format(insight.seo_score) }}/100 |
| 性能得分 | {{ "%.0f" | format(insight.performance_score) }}/100 |
| 安全得分 | {{ "%.0f" | format(insight.security_score) }}/100 |
| 技术得分 | {{ "%.0f" | format(insight.tech_score) }}/100 |

#### 💪 优势

{% for strength in insight.strengths %}
- {{ strength }}
{% endfor %}

#### ⚠️ 劣势

{% for weakness in insight.weaknesses %}
- {{ weakness }}
{% endfor %}

{% if insight.tech_highlights %}
#### 🔧 技术亮点

{% for highlight in insight.tech_highlights %}
- {{ highlight }}
{% endfor %}
{% endif %}

{% if insight.product_count > 0 %}
#### 🛍️ 产品信息

- **产品数量:** {{ insight.product_count }}个
- **价格区间:** {{ insight.price_range }}
{% if insight.main_categories %}
- **主要类别:** {{ insight.main_categories | join(', ') }}
{% endif %}
{% endif %}

---

{% endfor %}

{% if config.include_recommendations %}
## 💡 优化建议

{% for rec in recommendations %}
### {{ rec.title }}

**类别:** {{ rec.category }}  
**优先级:** {{ rec.priority }}  

{{ rec.description }}

{% if rec.actions %}
**具体行动:**

{% for action in rec.actions %}
- {{ action }}
{% endfor %}
{% endif %}

{% endfor %}
{% endif %}

---

**报告生成时间:** {{ metadata.generated_at.strftime('%Y年%m月%d日 %H:%M:%S') }}  
**数据仅供参考，具体决策请结合实际业务情况**
"""

def main():
    """
    主函数 - 演示报告生成功能
    """
    # 配置报告生成器
    config = ReportConfig(
        title="竞品分析报告",
        subtitle="基于AI智能分析的竞品研究报告",
        author="智能竞品分析工具",
        company="您的公司",
        output_formats=['html', 'markdown'],
        include_charts=True
    )
    
    # 创建报告生成器
    generator = IntelligentReportGenerator(config)
    
    # 示例分析结果
    sample_results = [
        {
            'url': 'https://example1.com',
            'seo_analysis': {
                'seo_score': 85,
                'title': '示例网站1',
                'meta_description': '这是一个示例网站',
                'headings': {'h1': ['主标题'], 'h2': ['副标题1', '副标题2']},
                'images': [{'src': 'image1.jpg', 'alt': '图片1'}],
                'issues': []
            },
            'performance_metrics': {
                'page_load_time': 2.5,
                'total_requests': 25,
                'total_page_size': 1024000
            },
            'security_analysis': {
                'security_headers': {'security_score': 75},
                'ssl_certificate': {'has_ssl': True}
            },
            'tech_stack': {
                'frontend_frameworks': ['React'],
                'backend_frameworks': ['Django'],
                'cdn_services': ['Cloudflare'],
                'web_servers': ['Nginx'],
                'analytics_tools': ['Google Analytics']
            },
            'product_analysis': {
                'products': [
                    {'name': '产品1', 'price': '¥199', 'category': '电子产品'},
                    {'name': '产品2', 'price': '¥299', 'category': '电子产品'}
                ]
            }
        }
    ]
    
    # 生成报告
    try:
        generated_files = generator.generate_comprehensive_report(sample_results)
        
        print("\n=== 报告生成完成 ===")
        for format_type, file_path in generated_files.items():
            print(f"{format_type.upper()}报告: {file_path}")
        
    except Exception as e:
        print(f"报告生成失败: {e}")

if __name__ == "__main__":
    main()