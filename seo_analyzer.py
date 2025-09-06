#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SEO分析器
功能：从网页内容中提取SEO相关数据，用于竞品SEO策略分析
作者：AI助手
"""

import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import Counter
from urllib.parse import urlparse, urljoin
import logging

@dataclass
class SEOMetrics:
    """
    SEO指标数据结构
    """
    url: str = ""
    title_tag: str = ""
    meta_description: str = ""
    h1_tags: List[str] = None
    h2_tags: List[str] = None
    h3_tags: List[str] = None
    h4_h6_tags: List[str] = None
    internal_links: List[Dict[str, str]] = None
    external_links: List[Dict[str, str]] = None
    images_info: List[Dict[str, str]] = None
    word_count: int = 0
    keyword_density: Dict[str, float] = None
    top_keywords: List[Tuple[str, int]] = None
    content_structure_score: float = 0.0
    seo_score: float = 0.0
    recommendations: List[str] = None
    
    def __post_init__(self):
        if self.h1_tags is None:
            self.h1_tags = []
        if self.h2_tags is None:
            self.h2_tags = []
        if self.h3_tags is None:
            self.h3_tags = []
        if self.h4_h6_tags is None:
            self.h4_h6_tags = []
        if self.internal_links is None:
            self.internal_links = []
        if self.external_links is None:
            self.external_links = []
        if self.images_info is None:
            self.images_info = []
        if self.keyword_density is None:
            self.keyword_density = {}
        if self.top_keywords is None:
            self.top_keywords = []
        if self.recommendations is None:
            self.recommendations = []

class SEOAnalyzer:
    """
    SEO分析器类
    分析网页内容的SEO表现和优化建议
    """
    
    def __init__(self):
        """
        初始化SEO分析器
        """
        self.logger = logging.getLogger(__name__)
        
        # 停用词列表（中英文）
        self.stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'among', 'this', 'that', 'these', 'those', 'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'will', 'would', 'should', 'could', 'can', 'may', 'might', 'must', 'shall'
        }
        
        # SEO评分权重
        self.seo_weights = {
            'title_tag': 0.2,
            'meta_description': 0.15,
            'h1_tags': 0.15,
            'content_structure': 0.15,
            'keyword_optimization': 0.15,
            'internal_links': 0.1,
            'images_optimization': 0.1
        }
    
    def analyze_seo_metrics(self, content: str, url: str = "") -> SEOMetrics:
        """
        分析SEO指标
        
        Args:
            content: 网页内容（Markdown格式）
            url: 页面URL
            
        Returns:
            SEOMetrics: SEO分析结果
        """
        metrics = SEOMetrics(url=url)
        
        try:
            # 提取标题标签
            metrics.title_tag = self._extract_title_tag(content)
            
            # 提取Meta描述
            metrics.meta_description = self._extract_meta_description(content)
            
            # 提取标题标签（H1-H6）
            heading_tags = self._extract_heading_tags(content)
            metrics.h1_tags = heading_tags['h1']
            metrics.h2_tags = heading_tags['h2']
            metrics.h3_tags = heading_tags['h3']
            metrics.h4_h6_tags = heading_tags['h4_h6']
            
            # 提取链接信息
            link_info = self._extract_links(content, url)
            metrics.internal_links = link_info['internal']
            metrics.external_links = link_info['external']
            
            # 提取图片信息
            metrics.images_info = self._extract_images_info(content)
            
            # 分析关键词
            keyword_analysis = self._analyze_keywords(content)
            metrics.word_count = keyword_analysis['word_count']
            metrics.keyword_density = keyword_analysis['density']
            metrics.top_keywords = keyword_analysis['top_keywords']
            
            # 计算内容结构得分
            metrics.content_structure_score = self._calculate_content_structure_score(metrics)
            
            # 计算总体SEO得分
            metrics.seo_score = self._calculate_seo_score(metrics)
            
            # 生成优化建议
            metrics.recommendations = self._generate_recommendations(metrics)
            
            self.logger.info(f"SEO分析完成，总分: {metrics.seo_score:.1f}/100")
            
        except Exception as e:
            self.logger.error(f"SEO分析时出错: {e}")
        
        return metrics
    
    def _extract_title_tag(self, content: str) -> str:
        """
        提取页面标题
        
        Args:
            content: 网页内容
            
        Returns:
            str: 页面标题
        """
        # 查找第一个H1标签作为标题
        h1_match = re.search(r'^#\s+(.+?)$', content, re.MULTILINE)
        if h1_match:
            return h1_match.group(1).strip()
        
        # 如果没有H1，查找第一行非空内容
        lines = content.split('\n')
        for line in lines:
            line = line.strip().lstrip('#').strip()
            if line and len(line) > 3:
                return line
        
        return ""
    
    def _extract_meta_description(self, content: str) -> str:
        """
        提取Meta描述（从内容中推断）
        
        Args:
            content: 网页内容
            
        Returns:
            str: Meta描述
        """
        # 查找描述相关的段落
        desc_patterns = [
            r'描述[：:]\s*([^\n]+)',
            r'简介[：:]\s*([^\n]+)',
            r'Description[：:]\s*([^\n]+)',
            r'Summary[：:]\s*([^\n]+)',
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                desc = match.group(1).strip()
                if 50 <= len(desc) <= 160:  # 理想的Meta描述长度
                    return desc
        
        # 如果没有找到，提取第一个段落的前160个字符
        paragraphs = content.split('\n\n')
        for para in paragraphs:
            para = para.strip()
            if len(para) > 50 and not para.startswith('#'):
                # 清理段落
                para = re.sub(r'\n+', ' ', para)
                para = re.sub(r'\s+', ' ', para)
                return para[:160] + ('...' if len(para) > 160 else '')
        
        return ""
    
    def _extract_heading_tags(self, content: str) -> Dict[str, List[str]]:
        """
        提取标题标签
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 各级标题标签
        """
        headings = {
            'h1': [],
            'h2': [],
            'h3': [],
            'h4_h6': []
        }
        
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                text = line.lstrip('#').strip()
                
                if level == 1:
                    headings['h1'].append(text)
                elif level == 2:
                    headings['h2'].append(text)
                elif level == 3:
                    headings['h3'].append(text)
                elif level >= 4:
                    headings['h4_h6'].append(text)
        
        return headings
    
    def _extract_links(self, content: str, base_url: str) -> Dict[str, List[Dict[str, str]]]:
        """
        提取链接信息
        
        Args:
            content: 网页内容
            base_url: 基础URL
            
        Returns:
            Dict: 内链和外链信息
        """
        links = {
            'internal': [],
            'external': []
        }
        
        # 提取Markdown链接
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        matches = re.findall(link_pattern, content)
        
        base_domain = urlparse(base_url).netloc if base_url else ''
        
        for text, url in matches:
            link_info = {
                'text': text.strip(),
                'url': url.strip(),
                'type': 'text'
            }
            
            # 判断是内链还是外链
            if url.startswith('http'):
                link_domain = urlparse(url).netloc
                if base_domain and link_domain == base_domain:
                    links['internal'].append(link_info)
                else:
                    links['external'].append(link_info)
            else:
                # 相对链接视为内链
                links['internal'].append(link_info)
        
        return links
    
    def _extract_images_info(self, content: str) -> List[Dict[str, str]]:
        """
        提取图片信息
        
        Args:
            content: 网页内容
            
        Returns:
            List[Dict]: 图片信息列表
        """
        images = []
        
        # 提取Markdown图片
        img_pattern = r'!\[([^\]]*)\]\(([^\)]+)\)'
        matches = re.findall(img_pattern, content)
        
        for alt_text, url in matches:
            image_info = {
                'alt_text': alt_text.strip(),
                'url': url.strip(),
                'has_alt': bool(alt_text.strip()),
                'file_type': self._get_image_type(url)
            }
            images.append(image_info)
        
        return images
    
    def _get_image_type(self, url: str) -> str:
        """
        获取图片类型
        
        Args:
            url: 图片URL
            
        Returns:
            str: 图片类型
        """
        url_lower = url.lower()
        if url_lower.endswith('.jpg') or url_lower.endswith('.jpeg'):
            return 'jpeg'
        elif url_lower.endswith('.png'):
            return 'png'
        elif url_lower.endswith('.gif'):
            return 'gif'
        elif url_lower.endswith('.svg'):
            return 'svg'
        elif url_lower.endswith('.webp'):
            return 'webp'
        else:
            return 'unknown'
    
    def _analyze_keywords(self, content: str) -> Dict:
        """
        分析关键词
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 关键词分析结果
        """
        # 清理内容，移除Markdown标记
        clean_content = self._clean_content_for_analysis(content)
        
        # 分词（简单的空格分词）
        words = re.findall(r'\b\w+\b', clean_content.lower())
        
        # 过滤停用词和短词
        filtered_words = [
            word for word in words 
            if len(word) >= 2 and word not in self.stop_words
        ]
        
        # 统计词频
        word_count = len(filtered_words)
        word_freq = Counter(filtered_words)
        
        # 计算关键词密度
        keyword_density = {}
        for word, freq in word_freq.items():
            density = (freq / word_count) * 100 if word_count > 0 else 0
            keyword_density[word] = round(density, 2)
        
        # 获取top关键词
        top_keywords = word_freq.most_common(20)
        
        return {
            'word_count': word_count,
            'density': keyword_density,
            'top_keywords': top_keywords
        }
    
    def _clean_content_for_analysis(self, content: str) -> str:
        """
        清理内容用于分析
        
        Args:
            content: 原始内容
            
        Returns:
            str: 清理后的内容
        """
        # 移除Markdown标记
        content = re.sub(r'#{1,6}\s+', '', content)  # 移除标题标记
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)  # 移除粗体标记
        content = re.sub(r'\*([^*]+)\*', r'\1', content)  # 移除斜体标记
        content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)  # 移除链接，保留文本
        content = re.sub(r'!\[[^\]]*\]\([^\)]+\)', '', content)  # 移除图片
        content = re.sub(r'`([^`]+)`', r'\1', content)  # 移除代码标记
        content = re.sub(r'\n+', ' ', content)  # 替换换行为空格
        content = re.sub(r'\s+', ' ', content)  # 合并多个空格
        
        return content.strip()
    
    def _calculate_content_structure_score(self, metrics: SEOMetrics) -> float:
        """
        计算内容结构得分
        
        Args:
            metrics: SEO指标
            
        Returns:
            float: 结构得分（0-100）
        """
        score = 0
        
        # H1标签评分（应该有且仅有一个）
        if len(metrics.h1_tags) == 1:
            score += 25
        elif len(metrics.h1_tags) == 0:
            score += 0  # 没有H1
        else:
            score += 10  # 多个H1
        
        # H2标签评分（应该有适量的H2）
        h2_count = len(metrics.h2_tags)
        if 2 <= h2_count <= 6:
            score += 25
        elif h2_count == 1:
            score += 15
        elif h2_count > 6:
            score += 10
        
        # H3标签评分
        h3_count = len(metrics.h3_tags)
        if h3_count > 0:
            score += 15
        
        # 内容长度评分
        if metrics.word_count >= 300:
            score += 20
        elif metrics.word_count >= 150:
            score += 15
        elif metrics.word_count >= 50:
            score += 10
        
        # 内链评分
        internal_count = len(metrics.internal_links)
        if internal_count >= 3:
            score += 15
        elif internal_count >= 1:
            score += 10
        
        return min(score, 100)
    
    def _calculate_seo_score(self, metrics: SEOMetrics) -> float:
        """
        计算总体SEO得分
        
        Args:
            metrics: SEO指标
            
        Returns:
            float: SEO总分（0-100）
        """
        score = 0
        
        # 标题标签得分
        title_score = 0
        if metrics.title_tag:
            title_len = len(metrics.title_tag)
            if 30 <= title_len <= 60:
                title_score = 100
            elif 20 <= title_len <= 70:
                title_score = 80
            elif title_len > 0:
                title_score = 60
        score += title_score * self.seo_weights['title_tag']
        
        # Meta描述得分
        desc_score = 0
        if metrics.meta_description:
            desc_len = len(metrics.meta_description)
            if 120 <= desc_len <= 160:
                desc_score = 100
            elif 80 <= desc_len <= 180:
                desc_score = 80
            elif desc_len > 0:
                desc_score = 60
        score += desc_score * self.seo_weights['meta_description']
        
        # H1标签得分
        h1_score = 100 if len(metrics.h1_tags) == 1 else (50 if len(metrics.h1_tags) > 1 else 0)
        score += h1_score * self.seo_weights['h1_tags']
        
        # 内容结构得分
        score += metrics.content_structure_score * self.seo_weights['content_structure'] / 100
        
        # 关键词优化得分
        keyword_score = 0
        if metrics.top_keywords:
            # 检查关键词密度是否合理（1-3%）
            top_keyword_density = list(metrics.keyword_density.values())[0] if metrics.keyword_density else 0
            if 1 <= top_keyword_density <= 3:
                keyword_score = 100
            elif 0.5 <= top_keyword_density <= 5:
                keyword_score = 80
            elif top_keyword_density > 0:
                keyword_score = 60
        score += keyword_score * self.seo_weights['keyword_optimization']
        
        # 内链得分
        internal_score = min(len(metrics.internal_links) * 20, 100)
        score += internal_score * self.seo_weights['internal_links']
        
        # 图片优化得分
        image_score = 0
        if metrics.images_info:
            images_with_alt = sum(1 for img in metrics.images_info if img['has_alt'])
            image_score = (images_with_alt / len(metrics.images_info)) * 100
        else:
            image_score = 100  # 没有图片也算满分
        score += image_score * self.seo_weights['images_optimization']
        
        return round(score, 1)
    
    def _generate_recommendations(self, metrics: SEOMetrics) -> List[str]:
        """
        生成SEO优化建议
        
        Args:
            metrics: SEO指标
            
        Returns:
            List[str]: 优化建议列表
        """
        recommendations = []
        
        # 标题建议
        if not metrics.title_tag:
            recommendations.append("添加页面标题（H1标签）")
        elif len(metrics.title_tag) < 30:
            recommendations.append("页面标题过短，建议30-60个字符")
        elif len(metrics.title_tag) > 60:
            recommendations.append("页面标题过长，建议30-60个字符")
        
        # Meta描述建议
        if not metrics.meta_description:
            recommendations.append("添加Meta描述，建议120-160个字符")
        elif len(metrics.meta_description) < 120:
            recommendations.append("Meta描述过短，建议120-160个字符")
        elif len(metrics.meta_description) > 160:
            recommendations.append("Meta描述过长，建议120-160个字符")
        
        # H1标签建议
        if len(metrics.h1_tags) == 0:
            recommendations.append("添加H1标签作为页面主标题")
        elif len(metrics.h1_tags) > 1:
            recommendations.append("页面应该只有一个H1标签")
        
        # H2标签建议
        if len(metrics.h2_tags) == 0:
            recommendations.append("添加H2标签来组织内容结构")
        elif len(metrics.h2_tags) > 8:
            recommendations.append("H2标签过多，建议控制在2-6个")
        
        # 内容长度建议
        if metrics.word_count < 150:
            recommendations.append("内容过短，建议至少300个词")
        elif metrics.word_count < 300:
            recommendations.append("内容偏短，建议增加到300个词以上")
        
        # 关键词密度建议
        if metrics.top_keywords:
            top_density = list(metrics.keyword_density.values())[0] if metrics.keyword_density else 0
            if top_density > 5:
                recommendations.append("主要关键词密度过高，可能被视为关键词堆砌")
            elif top_density < 0.5:
                recommendations.append("关键词密度过低，建议适当增加关键词使用")
        
        # 内链建议
        if len(metrics.internal_links) == 0:
            recommendations.append("添加内部链接来改善网站结构")
        elif len(metrics.internal_links) < 3:
            recommendations.append("增加更多内部链接来提升页面权重")
        
        # 图片优化建议
        if metrics.images_info:
            images_without_alt = [img for img in metrics.images_info if not img['has_alt']]
            if images_without_alt:
                recommendations.append(f"为{len(images_without_alt)}张图片添加Alt属性")
        
        # 外链建议
        if len(metrics.external_links) > 10:
            recommendations.append("外部链接过多，可能影响页面权重")
        
        return recommendations
    
    def compare_seo_metrics(self, metrics_list: List[SEOMetrics]) -> Dict:
        """
        比较多个页面的SEO指标
        
        Args:
            metrics_list: SEO指标列表
            
        Returns:
            Dict: 比较结果
        """
        if not metrics_list:
            return {}
        
        comparison = {
            'best_performer': None,
            'worst_performer': None,
            'average_score': 0,
            'score_range': {'min': 0, 'max': 0},
            'common_issues': [],
            'best_practices': []
        }
        
        # 找出最佳和最差表现者
        sorted_metrics = sorted(metrics_list, key=lambda x: x.seo_score, reverse=True)
        comparison['best_performer'] = sorted_metrics[0]
        comparison['worst_performer'] = sorted_metrics[-1]
        
        # 计算平均分
        total_score = sum(m.seo_score for m in metrics_list)
        comparison['average_score'] = round(total_score / len(metrics_list), 1)
        
        # 分数范围
        comparison['score_range']['max'] = sorted_metrics[0].seo_score
        comparison['score_range']['min'] = sorted_metrics[-1].seo_score
        
        # 分析常见问题
        all_recommendations = []
        for metrics in metrics_list:
            all_recommendations.extend(metrics.recommendations)
        
        recommendation_counter = Counter(all_recommendations)
        comparison['common_issues'] = recommendation_counter.most_common(5)
        
        # 最佳实践（从最佳表现者中提取）
        best = comparison['best_performer']
        if best.seo_score >= 80:
            if len(best.h1_tags) == 1:
                comparison['best_practices'].append("使用单一H1标签")
            if 30 <= len(best.title_tag) <= 60:
                comparison['best_practices'].append("标题长度适中")
            if 120 <= len(best.meta_description) <= 160:
                comparison['best_practices'].append("Meta描述长度合适")
            if len(best.internal_links) >= 3:
                comparison['best_practices'].append("充足的内部链接")
        
        return comparison
    
    def to_dict(self, metrics: SEOMetrics) -> Dict:
        """
        将SEO指标转换为字典格式
        
        Args:
            metrics: SEO指标对象
            
        Returns:
            Dict: SEO指标字典
        """
        return asdict(metrics)
    
    def to_json(self, metrics: SEOMetrics, indent: int = 2) -> str:
        """
        将SEO指标转换为JSON格式
        
        Args:
            metrics: SEO指标对象
            indent: JSON缩进
            
        Returns:
            str: JSON格式的SEO指标
        """
        return json.dumps(self.to_dict(metrics), ensure_ascii=False, indent=indent)

# 使用示例
if __name__ == "__main__":
    # 创建分析器实例
    analyzer = SEOAnalyzer()
    
    # 示例内容
    sample_content = """
# 高性能笔记本电脑推荐 - 2024年最新款

选择一款高性能笔记本电脑对于工作和娱乐都至关重要。本文将为您推荐几款2024年最新的高性能笔记本电脑，帮助您做出明智的选择。

## 游戏笔记本电脑

### ASUS ROG系列

华硕ROG系列笔记本电脑以其强大的性能和出色的散热系统而闻名。配备最新的RTX 4080显卡和Intel i9处理器，能够轻松应对各种大型游戏。

![游戏笔记本](https://example.com/gaming-laptop.jpg)

**主要特点：**
- 高刷新率显示屏
- 强大的散热系统
- RGB背光键盘
- 大容量SSD存储

## 商务笔记本电脑

### ThinkPad X1 Carbon

Lenovo ThinkPad X1 Carbon是商务人士的首选，轻薄便携且性能强劲。14英寸4K显示屏提供清晰的视觉体验。

### MacBook Pro

Apple MacBook Pro搭载M3芯片，在性能和续航方面都有出色表现。适合创意工作者和开发人员使用。

## 选购建议

在选择笔记本电脑时，需要考虑以下几个因素：

1. **用途需求** - 游戏、办公还是创意工作
2. **预算范围** - 确定可接受的价格区间
3. **便携性** - 是否需要经常携带
4. **性能要求** - CPU、GPU、内存等配置

更多笔记本电脑评测请访问我们的[评测页面](/reviews)，或查看[购买指南](/buying-guide)。

如需了解更多信息，请访问[官方网站](https://example.com)。
"""
    
    # 分析SEO指标
    seo_metrics = analyzer.analyze_seo_metrics(sample_content, "https://example.com/laptops")
    
    # 输出结果
    print("SEO分析结果：")
    print(f"SEO总分: {seo_metrics.seo_score}/100")
    print(f"内容结构得分: {seo_metrics.content_structure_score}/100")
    print(f"词数: {seo_metrics.word_count}")
    print(f"H1标签数量: {len(seo_metrics.h1_tags)}")
    print(f"H2标签数量: {len(seo_metrics.h2_tags)}")
    print(f"内部链接数量: {len(seo_metrics.internal_links)}")
    print(f"外部链接数量: {len(seo_metrics.external_links)}")
    print(f"图片数量: {len(seo_metrics.images_info)}")
    
    print("\n优化建议：")
    for i, rec in enumerate(seo_metrics.recommendations, 1):
        print(f"{i}. {rec}")
    
    print("\nTop 10 关键词：")
    for word, count in seo_metrics.top_keywords[:10]:
        density = seo_metrics.keyword_density.get(word, 0)
        print(f"{word}: {count}次 ({density}%)")