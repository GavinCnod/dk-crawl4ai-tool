#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据可视化模块
功能：为竞品分析结果生成图表和可视化报告
作者：AI助手
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
import numpy as np
from datetime import datetime, timedelta
from loguru import logger
import base64
from io import BytesIO

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

@dataclass
class VisualizationConfig:
    """
    可视化配置类
    """
    # 图表样式
    style: str = 'whitegrid'
    color_palette: str = 'husl'
    figure_size: Tuple[int, int] = (12, 8)
    dpi: int = 300
    
    # 输出设置
    output_format: str = 'png'  # png, jpg, svg, pdf
    save_charts: bool = True
    show_charts: bool = False
    
    # 图表配置
    include_watermark: bool = True
    chart_title_size: int = 16
    axis_label_size: int = 12
    legend_size: int = 10

class CompetitorVisualizer:
    """
    竞品数据可视化器
    """
    
    def __init__(self, config: VisualizationConfig = None):
        """
        初始化可视化器
        
        Args:
            config: 可视化配置
        """
        self.config = config or VisualizationConfig()
        self.logger = logger
        
        # 设置样式
        sns.set_style(self.config.style)
        sns.set_palette(self.config.color_palette)
        
        # 创建输出目录
        self.output_dir = Path("visualizations")
        self.output_dir.mkdir(exist_ok=True)
    
    def create_competitor_comparison_chart(self, competitors_data: List[Dict[str, Any]], 
                                         metrics: List[str] = None) -> str:
        """
        创建竞品对比图表
        
        Args:
            competitors_data: 竞品数据列表
            metrics: 要对比的指标列表
            
        Returns:
            str: 图表文件路径
        """
        if not metrics:
            metrics = ['seo_score', 'performance_score', 'security_score', 'tech_score']
        
        # 准备数据
        df_data = []
        for comp_data in competitors_data:
            row = {'competitor': comp_data.get('url', 'Unknown')}
            
            # 提取各项指标
            seo_data = comp_data.get('seo_analysis', {})
            row['seo_score'] = seo_data.get('seo_score', 0)
            
            performance_data = comp_data.get('performance_metrics', {})
            # 计算性能得分（基于加载时间）
            load_time = performance_data.get('page_load_time', 10)
            row['performance_score'] = max(0, 100 - (load_time * 20))
            
            security_data = comp_data.get('security_analysis', {})
            security_headers = security_data.get('security_headers', {})
            row['security_score'] = security_headers.get('security_score', 0)
            
            # 计算技术得分（基于技术栈现代化程度）
            tech_data = comp_data.get('tech_stack', {})
            tech_score = self._calculate_tech_score(tech_data)
            row['tech_score'] = tech_score
            
            df_data.append(row)
        
        df = pd.DataFrame(df_data)
        
        # 创建雷达图
        fig, ax = plt.subplots(figsize=self.config.figure_size, subplot_kw=dict(projection='polar'))
        
        # 设置角度
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        angles += angles[:1]  # 闭合图形
        
        # 绘制每个竞品
        colors = sns.color_palette(self.config.color_palette, len(df))
        
        for idx, (_, row) in enumerate(df.iterrows()):
            values = [row[metric] for metric in metrics]
            values += values[:1]  # 闭合图形
            
            ax.plot(angles, values, 'o-', linewidth=2, label=row['competitor'], color=colors[idx])
            ax.fill(angles, values, alpha=0.25, color=colors[idx])
        
        # 设置标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([self._translate_metric(m) for m in metrics])
        ax.set_ylim(0, 100)
        
        # 添加标题和图例
        plt.title('竞品综合对比分析', size=self.config.chart_title_size, pad=20)
        plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        
        # 保存图表
        chart_path = self.output_dir / f"competitor_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        plt.tight_layout()
        
        if self.config.save_charts:
            plt.savefig(chart_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"竞品对比图表已保存: {chart_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(chart_path)
    
    def create_seo_analysis_chart(self, seo_data: Dict[str, Any], competitor_name: str) -> str:
        """
        创建SEO分析图表
        
        Args:
            seo_data: SEO分析数据
            competitor_name: 竞品名称
            
        Returns:
            str: 图表文件路径
        """
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. SEO得分饼图
        seo_score = seo_data.get('seo_score', 0)
        remaining_score = 100 - seo_score
        
        ax1.pie([seo_score, remaining_score], 
                labels=[f'SEO得分: {seo_score}', f'待优化: {remaining_score}'],
                colors=['#2ecc71', '#e74c3c'],
                autopct='%1.1f%%',
                startangle=90)
        ax1.set_title('SEO总体得分', fontsize=self.config.chart_title_size)
        
        # 2. 关键词密度分布
        keyword_density = seo_data.get('keyword_analysis', {}).get('keyword_density', {})
        if keyword_density:
            keywords = list(keyword_density.keys())[:10]  # 取前10个关键词
            densities = [keyword_density[kw] for kw in keywords]
            
            ax2.barh(keywords, densities, color=sns.color_palette("viridis", len(keywords)))
            ax2.set_xlabel('密度 (%)')
            ax2.set_title('关键词密度分布', fontsize=self.config.chart_title_size)
            ax2.tick_params(axis='y', labelsize=8)
        
        # 3. 页面结构分析
        structure_data = {
            'H1标签': len(seo_data.get('headings', {}).get('h1', [])),
            'H2标签': len(seo_data.get('headings', {}).get('h2', [])),
            'H3标签': len(seo_data.get('headings', {}).get('h3', [])),
            '内部链接': len(seo_data.get('links', {}).get('internal', [])),
            '外部链接': len(seo_data.get('links', {}).get('external', [])),
            '图片数量': len(seo_data.get('images', []))
        }
        
        structure_labels = list(structure_data.keys())
        structure_values = list(structure_data.values())
        
        bars = ax3.bar(structure_labels, structure_values, 
                      color=sns.color_palette("Set2", len(structure_labels)))
        ax3.set_title('页面结构分析', fontsize=self.config.chart_title_size)
        ax3.set_ylabel('数量')
        ax3.tick_params(axis='x', rotation=45)
        
        # 在柱状图上添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # 4. SEO问题分析
        issues = seo_data.get('issues', [])
        if issues:
            issue_types = {}
            for issue in issues:
                issue_type = issue.get('type', 'other')
                issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
            
            if issue_types:
                ax4.pie(issue_types.values(), 
                       labels=issue_types.keys(),
                       autopct='%1.1f%%',
                       colors=sns.color_palette("Reds_r", len(issue_types)))
                ax4.set_title('SEO问题分布', fontsize=self.config.chart_title_size)
            else:
                ax4.text(0.5, 0.5, '未发现SEO问题', ha='center', va='center', 
                        transform=ax4.transAxes, fontsize=14)
                ax4.set_title('SEO问题分析', fontsize=self.config.chart_title_size)
        else:
            ax4.text(0.5, 0.5, '未发现SEO问题', ha='center', va='center', 
                    transform=ax4.transAxes, fontsize=14)
            ax4.set_title('SEO问题分析', fontsize=self.config.chart_title_size)
        
        plt.suptitle(f'{competitor_name} - SEO分析报告', fontsize=18, y=0.98)
        plt.tight_layout()
        
        # 保存图表
        chart_path = self.output_dir / f"seo_analysis_{competitor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        
        if self.config.save_charts:
            plt.savefig(chart_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"SEO分析图表已保存: {chart_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(chart_path)
    
    def create_performance_trend_chart(self, performance_history: List[Dict[str, Any]], 
                                     competitor_name: str) -> str:
        """
        创建性能趋势图表
        
        Args:
            performance_history: 性能历史数据
            competitor_name: 竞品名称
            
        Returns:
            str: 图表文件路径
        """
        if not performance_history:
            self.logger.warning("没有性能历史数据，无法生成趋势图")
            return ""
        
        # 准备数据
        df_data = []
        for record in performance_history:
            timestamp = record.get('timestamp', datetime.now())
            if isinstance(timestamp, (int, float)):
                timestamp = datetime.fromtimestamp(timestamp)
            
            performance = record.get('performance_metrics', {})
            df_data.append({
                'timestamp': timestamp,
                'load_time': performance.get('page_load_time', 0),
                'page_size': performance.get('total_page_size', 0) / 1024,  # KB
                'requests': performance.get('total_requests', 0)
            })
        
        df = pd.DataFrame(df_data)
        df = df.sort_values('timestamp')
        
        # 创建子图
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
        
        # 1. 加载时间趋势
        ax1.plot(df['timestamp'], df['load_time'], marker='o', linewidth=2, markersize=6)
        ax1.set_ylabel('加载时间 (秒)')
        ax1.set_title(f'{competitor_name} - 页面加载时间趋势', fontsize=self.config.chart_title_size)
        ax1.grid(True, alpha=0.3)
        
        # 添加平均线
        avg_load_time = df['load_time'].mean()
        ax1.axhline(y=avg_load_time, color='red', linestyle='--', alpha=0.7, 
                   label=f'平均值: {avg_load_time:.2f}s')
        ax1.legend()
        
        # 2. 页面大小趋势
        ax2.plot(df['timestamp'], df['page_size'], marker='s', linewidth=2, 
                markersize=6, color='orange')
        ax2.set_ylabel('页面大小 (KB)')
        ax2.set_title('页面大小趋势', fontsize=self.config.chart_title_size)
        ax2.grid(True, alpha=0.3)
        
        # 3. 请求数量趋势
        ax3.plot(df['timestamp'], df['requests'], marker='^', linewidth=2, 
                markersize=6, color='green')
        ax3.set_ylabel('请求数量')
        ax3.set_xlabel('时间')
        ax3.set_title('HTTP请求数量趋势', fontsize=self.config.chart_title_size)
        ax3.grid(True, alpha=0.3)
        
        # 格式化x轴时间显示
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # 保存图表
        chart_path = self.output_dir / f"performance_trend_{competitor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        
        if self.config.save_charts:
            plt.savefig(chart_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"性能趋势图表已保存: {chart_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(chart_path)
    
    def create_tech_stack_comparison(self, competitors_data: List[Dict[str, Any]]) -> str:
        """
        创建技术栈对比图表
        
        Args:
            competitors_data: 竞品数据列表
            
        Returns:
            str: 图表文件路径
        """
        # 收集所有技术栈信息
        all_techs = {
            'frontend_frameworks': set(),
            'backend_frameworks': set(),
            'javascript_libraries': set(),
            'css_frameworks': set(),
            'web_servers': set(),
            'cdn_services': set(),
            'analytics_tools': set()
        }
        
        competitor_techs = {}
        
        for comp_data in competitors_data:
            comp_name = comp_data.get('url', 'Unknown')
            tech_stack = comp_data.get('tech_stack', {})
            
            competitor_techs[comp_name] = {}
            
            for category in all_techs.keys():
                techs = tech_stack.get(category, [])
                if techs:
                    all_techs[category].update(techs)
                    competitor_techs[comp_name][category] = techs
                else:
                    competitor_techs[comp_name][category] = []
        
        # 创建热力图数据
        categories = list(all_techs.keys())
        competitors = list(competitor_techs.keys())
        
        # 计算每个类别的技术数量
        heatmap_data = []
        for comp in competitors:
            row = []
            for category in categories:
                tech_count = len(competitor_techs[comp].get(category, []))
                row.append(tech_count)
            heatmap_data.append(row)
        
        # 创建热力图
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # 翻译类别名称
        category_labels = [self._translate_tech_category(cat) for cat in categories]
        
        sns.heatmap(heatmap_data, 
                   xticklabels=category_labels,
                   yticklabels=competitors,
                   annot=True, 
                   fmt='d',
                   cmap='YlOrRd',
                   cbar_kws={'label': '技术数量'},
                   ax=ax)
        
        plt.title('竞品技术栈对比热力图', fontsize=self.config.chart_title_size, pad=20)
        plt.xlabel('技术类别', fontsize=self.config.axis_label_size)
        plt.ylabel('竞品网站', fontsize=self.config.axis_label_size)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        plt.tight_layout()
        
        # 保存图表
        chart_path = self.output_dir / f"tech_stack_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        
        if self.config.save_charts:
            plt.savefig(chart_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"技术栈对比图表已保存: {chart_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(chart_path)
    
    def create_product_analysis_chart(self, product_data: Dict[str, Any], 
                                    competitor_name: str) -> str:
        """
        创建产品分析图表
        
        Args:
            product_data: 产品分析数据
            competitor_name: 竞品名称
            
        Returns:
            str: 图表文件路径
        """
        products = product_data.get('products', [])
        if not products:
            self.logger.warning("没有产品数据，无法生成产品分析图表")
            return ""
        
        # 准备数据
        prices = []
        categories = []
        brands = []
        
        for product in products:
            price_str = product.get('price', '0')
            # 提取价格数字
            price_match = re.search(r'[\d,]+\.?\d*', str(price_str).replace(',', ''))
            if price_match:
                try:
                    price = float(price_match.group())
                    prices.append(price)
                    categories.append(product.get('category', '未分类'))
                    brands.append(product.get('brand', '未知品牌'))
                except ValueError:
                    continue
        
        if not prices:
            self.logger.warning("没有有效的价格数据")
            return ""
        
        # 创建子图
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. 价格分布直方图
        ax1.hist(prices, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        ax1.set_xlabel('价格')
        ax1.set_ylabel('产品数量')
        ax1.set_title('产品价格分布', fontsize=self.config.chart_title_size)
        ax1.grid(True, alpha=0.3)
        
        # 添加统计信息
        mean_price = np.mean(prices)
        median_price = np.median(prices)
        ax1.axvline(mean_price, color='red', linestyle='--', label=f'平均价格: ¥{mean_price:.2f}')
        ax1.axvline(median_price, color='green', linestyle='--', label=f'中位价格: ¥{median_price:.2f}')
        ax1.legend()
        
        # 2. 品类分布饼图
        category_counts = pd.Series(categories).value_counts()
        if len(category_counts) > 0:
            ax2.pie(category_counts.values, 
                   labels=category_counts.index,
                   autopct='%1.1f%%',
                   colors=sns.color_palette("Set3", len(category_counts)))
            ax2.set_title('产品品类分布', fontsize=self.config.chart_title_size)
        
        # 3. 品牌分布
        brand_counts = pd.Series(brands).value_counts().head(10)  # 取前10个品牌
        if len(brand_counts) > 0:
            ax3.barh(brand_counts.index, brand_counts.values, 
                    color=sns.color_palette("viridis", len(brand_counts)))
            ax3.set_xlabel('产品数量')
            ax3.set_title('主要品牌分布', fontsize=self.config.chart_title_size)
            ax3.tick_params(axis='y', labelsize=10)
        
        # 4. 价格区间分析
        price_ranges = ['0-100', '100-500', '500-1000', '1000-5000', '5000+']
        price_range_counts = [0] * 5
        
        for price in prices:
            if price < 100:
                price_range_counts[0] += 1
            elif price < 500:
                price_range_counts[1] += 1
            elif price < 1000:
                price_range_counts[2] += 1
            elif price < 5000:
                price_range_counts[3] += 1
            else:
                price_range_counts[4] += 1
        
        bars = ax4.bar(price_ranges, price_range_counts, 
                      color=sns.color_palette("coolwarm", len(price_ranges)))
        ax4.set_xlabel('价格区间 (¥)')
        ax4.set_ylabel('产品数量')
        ax4.set_title('价格区间分布', fontsize=self.config.chart_title_size)
        
        # 在柱状图上添加数值标签
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax4.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom')
        
        plt.suptitle(f'{competitor_name} - 产品分析报告', fontsize=18, y=0.98)
        plt.tight_layout()
        
        # 保存图表
        chart_path = self.output_dir / f"product_analysis_{competitor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        
        if self.config.save_charts:
            plt.savefig(chart_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"产品分析图表已保存: {chart_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(chart_path)
    
    def create_comprehensive_dashboard(self, competitors_data: List[Dict[str, Any]]) -> str:
        """
        创建综合仪表板
        
        Args:
            competitors_data: 竞品数据列表
            
        Returns:
            str: 仪表板文件路径
        """
        # 创建大型仪表板
        fig = plt.figure(figsize=(20, 16))
        
        # 定义网格布局
        gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)
        
        # 1. 综合得分对比 (左上角，2x2)
        ax1 = fig.add_subplot(gs[0:2, 0:2])
        self._plot_comprehensive_scores(competitors_data, ax1)
        
        # 2. 性能对比 (右上角，1x2)
        ax2 = fig.add_subplot(gs[0, 2:4])
        self._plot_performance_comparison(competitors_data, ax2)
        
        # 3. SEO得分对比 (右上角下方，1x2)
        ax3 = fig.add_subplot(gs[1, 2:4])
        self._plot_seo_comparison(competitors_data, ax3)
        
        # 4. 技术栈现代化程度 (左下角，1x2)
        ax4 = fig.add_subplot(gs[2, 0:2])
        self._plot_tech_modernization(competitors_data, ax4)
        
        # 5. 安全性对比 (右下角，1x2)
        ax5 = fig.add_subplot(gs[2, 2:4])
        self._plot_security_comparison(competitors_data, ax5)
        
        # 6. 市场定位分析 (底部，1x4)
        ax6 = fig.add_subplot(gs[3, :])
        self._plot_market_positioning(competitors_data, ax6)
        
        plt.suptitle('竞品分析综合仪表板', fontsize=24, y=0.98)
        
        # 保存仪表板
        dashboard_path = self.output_dir / f"comprehensive_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{self.config.output_format}"
        
        if self.config.save_charts:
            plt.savefig(dashboard_path, dpi=self.config.dpi, bbox_inches='tight')
            self.logger.info(f"综合仪表板已保存: {dashboard_path}")
        
        if self.config.show_charts:
            plt.show()
        else:
            plt.close()
        
        return str(dashboard_path)
    
    def _plot_comprehensive_scores(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制综合得分对比
        """
        competitors = []
        seo_scores = []
        performance_scores = []
        security_scores = []
        tech_scores = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            
            # SEO得分
            seo_data = comp_data.get('seo_analysis', {})
            seo_scores.append(seo_data.get('seo_score', 0))
            
            # 性能得分
            performance_data = comp_data.get('performance_metrics', {})
            load_time = performance_data.get('page_load_time', 10)
            performance_scores.append(max(0, 100 - (load_time * 20)))
            
            # 安全得分
            security_data = comp_data.get('security_analysis', {})
            security_headers = security_data.get('security_headers', {})
            security_scores.append(security_headers.get('security_score', 0))
            
            # 技术得分
            tech_data = comp_data.get('tech_stack', {})
            tech_scores.append(self._calculate_tech_score(tech_data))
        
        x = np.arange(len(competitors))
        width = 0.2
        
        ax.bar(x - 1.5*width, seo_scores, width, label='SEO得分', alpha=0.8)
        ax.bar(x - 0.5*width, performance_scores, width, label='性能得分', alpha=0.8)
        ax.bar(x + 0.5*width, security_scores, width, label='安全得分', alpha=0.8)
        ax.bar(x + 1.5*width, tech_scores, width, label='技术得分', alpha=0.8)
        
        ax.set_xlabel('竞品网站')
        ax.set_ylabel('得分')
        ax.set_title('综合得分对比', fontsize=self.config.chart_title_size)
        ax.set_xticks(x)
        ax.set_xticklabels([comp.split('/')[-1] for comp in competitors], rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_performance_comparison(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制性能对比
        """
        competitors = []
        load_times = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            performance_data = comp_data.get('performance_metrics', {})
            load_times.append(performance_data.get('page_load_time', 0))
        
        bars = ax.bar(range(len(competitors)), load_times, 
                     color=sns.color_palette("Reds_r", len(competitors)))
        
        ax.set_xlabel('竞品网站')
        ax.set_ylabel('加载时间 (秒)')
        ax.set_title('页面加载时间对比', fontsize=self.config.chart_title_size)
        ax.set_xticks(range(len(competitors)))
        ax.set_xticklabels([comp.split('/')[-1] for comp in competitors], rotation=45, ha='right')
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}s', ha='center', va='bottom')
    
    def _plot_seo_comparison(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制SEO对比
        """
        competitors = []
        seo_scores = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            seo_data = comp_data.get('seo_analysis', {})
            seo_scores.append(seo_data.get('seo_score', 0))
        
        bars = ax.bar(range(len(competitors)), seo_scores, 
                     color=sns.color_palette("Greens", len(competitors)))
        
        ax.set_xlabel('竞品网站')
        ax.set_ylabel('SEO得分')
        ax.set_title('SEO得分对比', fontsize=self.config.chart_title_size)
        ax.set_xticks(range(len(competitors)))
        ax.set_xticklabels([comp.split('/')[-1] for comp in competitors], rotation=45, ha='right')
        ax.set_ylim(0, 100)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom')
    
    def _plot_tech_modernization(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制技术现代化程度
        """
        competitors = []
        tech_scores = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            tech_data = comp_data.get('tech_stack', {})
            tech_scores.append(self._calculate_tech_score(tech_data))
        
        bars = ax.bar(range(len(competitors)), tech_scores, 
                     color=sns.color_palette("Blues", len(competitors)))
        
        ax.set_xlabel('竞品网站')
        ax.set_ylabel('技术现代化得分')
        ax.set_title('技术栈现代化程度', fontsize=self.config.chart_title_size)
        ax.set_xticks(range(len(competitors)))
        ax.set_xticklabels([comp.split('/')[-1] for comp in competitors], rotation=45, ha='right')
        ax.set_ylim(0, 100)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom')
    
    def _plot_security_comparison(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制安全性对比
        """
        competitors = []
        security_scores = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            security_data = comp_data.get('security_analysis', {})
            security_headers = security_data.get('security_headers', {})
            security_scores.append(security_headers.get('security_score', 0))
        
        bars = ax.bar(range(len(competitors)), security_scores, 
                     color=sns.color_palette("Oranges", len(competitors)))
        
        ax.set_xlabel('竞品网站')
        ax.set_ylabel('安全得分')
        ax.set_title('安全性对比', fontsize=self.config.chart_title_size)
        ax.set_xticks(range(len(competitors)))
        ax.set_xticklabels([comp.split('/')[-1] for comp in competitors], rotation=45, ha='right')
        ax.set_ylim(0, 100)
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}', ha='center', va='bottom')
    
    def _plot_market_positioning(self, competitors_data: List[Dict[str, Any]], ax):
        """
        绘制市场定位分析（散点图）
        """
        competitors = []
        tech_scores = []
        performance_scores = []
        
        for comp_data in competitors_data:
            competitors.append(comp_data.get('url', 'Unknown'))
            
            # 技术得分
            tech_data = comp_data.get('tech_stack', {})
            tech_scores.append(self._calculate_tech_score(tech_data))
            
            # 性能得分
            performance_data = comp_data.get('performance_metrics', {})
            load_time = performance_data.get('page_load_time', 10)
            performance_scores.append(max(0, 100 - (load_time * 20)))
        
        # 创建散点图
        colors = sns.color_palette("Set1", len(competitors))
        
        for i, (comp, tech, perf) in enumerate(zip(competitors, tech_scores, performance_scores)):
            ax.scatter(tech, perf, s=200, c=[colors[i]], alpha=0.7, 
                      label=comp.split('/')[-1])
            ax.annotate(comp.split('/')[-1], (tech, perf), 
                       xytext=(5, 5), textcoords='offset points', fontsize=8)
        
        ax.set_xlabel('技术现代化得分')
        ax.set_ylabel('性能得分')
        ax.set_title('市场定位分析（技术 vs 性能）', fontsize=self.config.chart_title_size)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        
        # 添加象限标识
        ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(x=50, color='gray', linestyle='--', alpha=0.5)
        
        # 象限标签
        ax.text(25, 75, '高性能\n低技术', ha='center', va='center', 
               bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
        ax.text(75, 75, '高性能\n高技术', ha='center', va='center',
               bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
        ax.text(25, 25, '低性能\n低技术', ha='center', va='center',
               bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))
        ax.text(75, 25, '低性能\n高技术', ha='center', va='center',
               bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.5))
    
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
    
    def _translate_metric(self, metric: str) -> str:
        """
        翻译指标名称
        
        Args:
            metric: 英文指标名
            
        Returns:
            str: 中文指标名
        """
        translations = {
            'seo_score': 'SEO得分',
            'performance_score': '性能得分',
            'security_score': '安全得分',
            'tech_score': '技术得分'
        }
        return translations.get(metric, metric)
    
    def _translate_tech_category(self, category: str) -> str:
        """
        翻译技术类别名称
        
        Args:
            category: 英文类别名
            
        Returns:
            str: 中文类别名
        """
        translations = {
            'frontend_frameworks': '前端框架',
            'backend_frameworks': '后端框架',
            'javascript_libraries': 'JS库',
            'css_frameworks': 'CSS框架',
            'web_servers': 'Web服务器',
            'cdn_services': 'CDN服务',
            'analytics_tools': '分析工具'
        }
        return translations.get(category, category)
    
    def generate_chart_summary(self, chart_paths: List[str]) -> str:
        """
        生成图表汇总报告
        
        Args:
            chart_paths: 图表文件路径列表
            
        Returns:
            str: HTML格式的汇总报告
        """
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>竞品分析可视化报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 3px solid #007bff;
            padding-bottom: 10px;
        }}
        .chart-section {{
            margin-bottom: 40px;
        }}
        .chart-title {{
            font-size: 18px;
            font-weight: bold;
            color: #555;
            margin-bottom: 15px;
        }}
        .chart-image {{
            width: 100%;
            max-width: 800px;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        .timestamp {{
            text-align: center;
            color: #888;
            font-size: 14px;
            margin-top: 30px;
        }}
        .summary-stats {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 30px;
        }}
        .stat-item {{
            display: inline-block;
            margin: 10px 20px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 24px;
            font-weight: bold;
            color: #007bff;
        }}
        .stat-label {{
            font-size: 14px;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🏆 竞品分析可视化报告</h1>
        
        <div class="summary-stats">
            <div class="stat-item">
                <div class="stat-number">{len(chart_paths)}</div>
                <div class="stat-label">生成图表数量</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{datetime.now().strftime('%Y-%m-%d')}</div>
                <div class="stat-label">分析日期</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{datetime.now().strftime('%H:%M')}</div>
                <div class="stat-label">生成时间</div>
            </div>
        </div>
"""
        
        # 添加每个图表
        for i, chart_path in enumerate(chart_paths, 1):
            chart_name = Path(chart_path).stem
            # 将图表转换为base64编码
            try:
                with open(chart_path, 'rb') as f:
                    chart_data = base64.b64encode(f.read()).decode()
                
                html_content += f"""
        <div class="chart-section">
            <div class="chart-title">📊 图表 {i}: {chart_name}</div>
            <img src="data:image/{self.config.output_format};base64,{chart_data}" 
                 alt="{chart_name}" class="chart-image">
        </div>
"""
            except Exception as e:
                self.logger.warning(f"无法读取图表文件 {chart_path}: {e}")
                html_content += f"""
        <div class="chart-section">
            <div class="chart-title">📊 图表 {i}: {chart_name}</div>
            <p>图表加载失败: {chart_path}</p>
        </div>
"""
        
        html_content += f"""
        <div class="timestamp">
            <p>报告生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</p>
            <p>由智能竞品分析工具自动生成</p>
        </div>
    </div>
</body>
</html>
"""
        
        # 保存HTML报告
        html_path = self.output_dir / f"visualization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"可视化汇总报告已保存: {html_path}")
        return str(html_path)

def create_sample_visualization():
    """
    创建示例可视化
    """
    # 示例数据
    sample_data = [
        {
            'url': 'https://competitor1.com',
            'seo_analysis': {'seo_score': 85},
            'performance_metrics': {'page_load_time': 2.1, 'total_page_size': 1024000, 'total_requests': 25},
            'security_analysis': {'security_headers': {'security_score': 75}},
            'tech_stack': {
                'frontend_frameworks': ['React'],
                'backend_frameworks': ['Django'],
                'javascript_libraries': ['jQuery', 'Lodash'],
                'css_frameworks': ['Bootstrap'],
                'web_servers': ['Nginx'],
                'cdn_services': ['Cloudflare'],
                'analytics_tools': ['Google Analytics']
            }
        },
        {
            'url': 'https://competitor2.com',
            'seo_analysis': {'seo_score': 72},
            'performance_metrics': {'page_load_time': 3.5, 'total_page_size': 2048000, 'total_requests': 45},
            'security_analysis': {'security_headers': {'security_score': 60}},
            'tech_stack': {
                'frontend_frameworks': ['Vue.js'],
                'backend_frameworks': ['Express.js'],
                'javascript_libraries': ['Axios'],
                'css_frameworks': ['Tailwind CSS'],
                'web_servers': ['Apache'],
                'cdn_services': [],
                'analytics_tools': ['Baidu Analytics']
            }
        }
    ]
    
    # 创建可视化器
    config = VisualizationConfig(show_charts=True)
    visualizer = CompetitorVisualizer(config)
    
    # 生成各种图表
    chart_paths = []
    
    # 竞品对比图表
    chart_path = visualizer.create_competitor_comparison_chart(sample_data)
    if chart_path:
        chart_paths.append(chart_path)
    
    # 技术栈对比
    chart_path = visualizer.create_tech_stack_comparison(sample_data)
    if chart_path:
        chart_paths.append(chart_path)
    
    # 综合仪表板
    chart_path = visualizer.create_comprehensive_dashboard(sample_data)
    if chart_path:
        chart_paths.append(chart_path)
    
    # 生成汇总报告
    if chart_paths:
        html_report = visualizer.generate_chart_summary(chart_paths)
        print(f"\n📊 可视化报告已生成: {html_report}")
        print(f"📈 共生成 {len(chart_paths)} 个图表")
    
    return chart_paths

if __name__ == "__main__":
    # 运行示例
    print("🎨 开始生成竞品分析可视化图表...")
    charts = create_sample_visualization()
    print("✅ 可视化生成完成！")