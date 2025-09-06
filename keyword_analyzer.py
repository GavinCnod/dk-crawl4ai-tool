#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能关键词分析器
功能：深度分析竞品的关键词策略、内容营销和搜索引擎优化
作者：AI助手
"""

import re
import json
import requests
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, asdict
from collections import Counter, defaultdict
from urllib.parse import urljoin, urlparse
from pathlib import Path
from loguru import logger
import jieba
import jieba.analyse
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

@dataclass
class KeywordMetrics:
    """
    关键词指标类
    """
    keyword: str
    frequency: int
    density: float
    position_score: float  # 位置权重得分
    importance_score: float  # 重要性得分
    category: str  # 关键词类别
    search_volume: int = 0  # 搜索量（如果有API）
    competition: str = "unknown"  # 竞争程度
    cpc: float = 0.0  # 每次点击成本

@dataclass
class ContentAnalysis:
    """
    内容分析结果类
    """
    url: str
    title: str
    word_count: int
    readability_score: float
    keyword_density: Dict[str, float]
    semantic_keywords: List[str]
    content_topics: List[str]
    content_quality_score: float
    meta_keywords: List[str]
    alt_text_keywords: List[str]

@dataclass
class CompetitorKeywordProfile:
    """
    竞品关键词画像类
    """
    competitor_name: str
    domain: str
    primary_keywords: List[KeywordMetrics]
    secondary_keywords: List[KeywordMetrics]
    long_tail_keywords: List[KeywordMetrics]
    brand_keywords: List[str]
    content_themes: List[str]
    keyword_gaps: List[str]  # 关键词空白
    content_strategy: str
    seo_focus_areas: List[str]

class IntelligentKeywordAnalyzer:
    """
    智能关键词分析器
    """
    
    def __init__(self):
        """
        初始化关键词分析器
        """
        self.logger = logger
        
        # 初始化jieba分词
        jieba.initialize()
        
        # 加载停用词
        self.stop_words = self._load_stop_words()
        
        # 关键词分类规则
        self.keyword_categories = {
            'brand': ['品牌', '公司', '官网', '官方'],
            'product': ['产品', '商品', '服务', '解决方案'],
            'price': ['价格', '费用', '成本', '报价', '优惠', '折扣'],
            'quality': ['质量', '品质', '性能', '效果', '评价'],
            'comparison': ['对比', '比较', '区别', '差异', '选择'],
            'location': ['地区', '城市', '本地', '附近', '周边'],
            'action': ['购买', '咨询', '联系', '预约', '下载']
        }
        
        # 创建输出目录
        self.output_dir = Path("keyword_analysis")
        self.output_dir.mkdir(exist_ok=True)
    
    def analyze_competitor_keywords(self, url: str, html_content: str, 
                                  additional_pages: List[str] = None) -> CompetitorKeywordProfile:
        """
        分析竞品关键词策略
        
        Args:
            url: 竞品网站URL
            html_content: 网页HTML内容
            additional_pages: 额外页面URL列表
            
        Returns:
            CompetitorKeywordProfile: 竞品关键词画像
        """
        self.logger.info(f"开始分析竞品关键词: {url}")
        
        # 解析域名和竞品名称
        domain = urlparse(url).netloc
        competitor_name = domain.replace('www.', '').replace('.com', '').replace('.cn', '')
        
        # 分析主页内容
        main_content_analysis = self._analyze_page_content(url, html_content)
        
        # 分析额外页面（如果提供）
        additional_analyses = []
        if additional_pages:
            for page_url in additional_pages[:5]:  # 限制分析页面数量
                try:
                    page_content = self._fetch_page_content(page_url)
                    if page_content:
                        analysis = self._analyze_page_content(page_url, page_content)
                        additional_analyses.append(analysis)
                except Exception as e:
                    self.logger.warning(f"无法分析页面 {page_url}: {e}")
        
        # 合并所有分析结果
        all_analyses = [main_content_analysis] + additional_analyses
        
        # 提取和分类关键词
        all_keywords = self._extract_all_keywords(all_analyses)
        primary_keywords, secondary_keywords, long_tail_keywords = self._classify_keywords(all_keywords)
        
        # 识别品牌关键词
        brand_keywords = self._identify_brand_keywords(all_analyses, competitor_name)
        
        # 分析内容主题
        content_themes = self._analyze_content_themes(all_analyses)
        
        # 识别关键词空白
        keyword_gaps = self._identify_keyword_gaps(all_keywords)
        
        # 分析内容策略
        content_strategy = self._analyze_content_strategy(all_analyses)
        
        # 识别SEO重点领域
        seo_focus_areas = self._identify_seo_focus_areas(all_analyses)
        
        return CompetitorKeywordProfile(
            competitor_name=competitor_name,
            domain=domain,
            primary_keywords=primary_keywords,
            secondary_keywords=secondary_keywords,
            long_tail_keywords=long_tail_keywords,
            brand_keywords=brand_keywords,
            content_themes=content_themes,
            keyword_gaps=keyword_gaps,
            content_strategy=content_strategy,
            seo_focus_areas=seo_focus_areas
        )
    
    def compare_keyword_strategies(self, profiles: List[CompetitorKeywordProfile]) -> Dict[str, Any]:
        """
        对比多个竞品的关键词策略
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Dict[str, Any]: 对比分析结果
        """
        self.logger.info(f"开始对比{len(profiles)}个竞品的关键词策略")
        
        # 关键词重叠分析
        keyword_overlap = self._analyze_keyword_overlap(profiles)
        
        # 关键词空白机会
        gap_opportunities = self._find_gap_opportunities(profiles)
        
        # 内容主题对比
        theme_comparison = self._compare_content_themes(profiles)
        
        # 关键词竞争强度分析
        competition_analysis = self._analyze_keyword_competition(profiles)
        
        # 生成策略建议
        strategy_recommendations = self._generate_keyword_strategy_recommendations(profiles)
        
        return {
            'keyword_overlap': keyword_overlap,
            'gap_opportunities': gap_opportunities,
            'theme_comparison': theme_comparison,
            'competition_analysis': competition_analysis,
            'strategy_recommendations': strategy_recommendations,
            'analysis_summary': self._generate_comparison_summary(profiles)
        }
    
    def generate_keyword_report(self, profiles: List[CompetitorKeywordProfile], 
                              comparison_results: Dict[str, Any]) -> str:
        """
        生成关键词分析报告
        
        Args:
            profiles: 竞品关键词画像列表
            comparison_results: 对比分析结果
            
        Returns:
            str: 报告文件路径
        """
        self.logger.info("生成关键词分析报告")
        
        # 创建可视化图表
        chart_paths = self._create_keyword_visualizations(profiles, comparison_results)
        
        # 生成报告内容
        report_content = self._generate_report_content(profiles, comparison_results, chart_paths)
        
        # 保存报告
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_path = self.output_dir / f"keyword_analysis_report_{timestamp}.md"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        # 生成Excel数据表
        excel_path = self._generate_excel_report(profiles, comparison_results)
        
        self.logger.info(f"关键词分析报告已生成: {report_path}")
        self.logger.info(f"Excel数据表已生成: {excel_path}")
        
        return str(report_path)
    
    def _analyze_page_content(self, url: str, html_content: str) -> ContentAnalysis:
        """
        分析单个页面内容
        
        Args:
            url: 页面URL
            html_content: HTML内容
            
        Returns:
            ContentAnalysis: 内容分析结果
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取标题
        title = soup.find('title')
        title_text = title.get_text().strip() if title else ""
        
        # 提取正文内容
        text_content = self._extract_text_content(soup)
        
        # 计算词数
        word_count = len(text_content)
        
        # 分词和关键词提取
        words = list(jieba.cut(text_content))
        words = [w.strip() for w in words if w.strip() and w not in self.stop_words and len(w) > 1]
        
        # 计算关键词密度
        word_freq = Counter(words)
        total_words = len(words)
        keyword_density = {word: (freq / total_words) * 100 for word, freq in word_freq.most_common(50)}
        
        # 提取语义关键词
        semantic_keywords = jieba.analyse.extract_tags(text_content, topK=20, withWeight=False)
        
        # 分析内容主题
        content_topics = self._extract_content_topics(text_content)
        
        # 计算内容质量得分
        content_quality_score = self._calculate_content_quality_score(text_content, title_text)
        
        # 提取Meta关键词
        meta_keywords = self._extract_meta_keywords(soup)
        
        # 提取图片Alt文本关键词
        alt_text_keywords = self._extract_alt_text_keywords(soup)
        
        # 计算可读性得分
        readability_score = self._calculate_readability_score(text_content)
        
        return ContentAnalysis(
            url=url,
            title=title_text,
            word_count=word_count,
            readability_score=readability_score,
            keyword_density=keyword_density,
            semantic_keywords=semantic_keywords,
            content_topics=content_topics,
            content_quality_score=content_quality_score,
            meta_keywords=meta_keywords,
            alt_text_keywords=alt_text_keywords
        )
    
    def _extract_text_content(self, soup: BeautifulSoup) -> str:
        """
        提取页面文本内容
        
        Args:
            soup: BeautifulSoup对象
            
        Returns:
            str: 清理后的文本内容
        """
        # 移除脚本和样式标签
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 提取文本
        text = soup.get_text()
        
        # 清理文本
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _extract_all_keywords(self, analyses: List[ContentAnalysis]) -> List[KeywordMetrics]:
        """
        从所有页面分析中提取关键词
        
        Args:
            analyses: 内容分析结果列表
            
        Returns:
            List[KeywordMetrics]: 关键词指标列表
        """
        all_keywords = defaultdict(lambda: {'freq': 0, 'positions': [], 'pages': set()})
        
        for analysis in analyses:
            # 处理关键词密度数据
            for keyword, density in analysis.keyword_density.items():
                all_keywords[keyword]['freq'] += int(density * analysis.word_count / 100)
                all_keywords[keyword]['pages'].add(analysis.url)
            
            # 处理语义关键词（给予更高权重）
            for keyword in analysis.semantic_keywords:
                if keyword in all_keywords:
                    all_keywords[keyword]['freq'] += 5  # 语义关键词加权
        
        # 转换为KeywordMetrics对象
        keyword_metrics = []
        total_pages = len(analyses)
        
        for keyword, data in all_keywords.items():
            if data['freq'] >= 2:  # 过滤低频词
                # 计算各项指标
                frequency = data['freq']
                page_coverage = len(data['pages']) / total_pages
                
                # 计算位置权重得分（标题、H标签等位置权重更高）
                position_score = self._calculate_position_score(keyword, analyses)
                
                # 计算重要性得分
                importance_score = self._calculate_importance_score(frequency, page_coverage, position_score)
                
                # 分类关键词
                category = self._categorize_keyword(keyword)
                
                keyword_metrics.append(KeywordMetrics(
                    keyword=keyword,
                    frequency=frequency,
                    density=frequency / sum(a.word_count for a in analyses) * 100,
                    position_score=position_score,
                    importance_score=importance_score,
                    category=category
                ))
        
        # 按重要性得分排序
        keyword_metrics.sort(key=lambda x: x.importance_score, reverse=True)
        
        return keyword_metrics
    
    def _classify_keywords(self, keywords: List[KeywordMetrics]) -> Tuple[List[KeywordMetrics], List[KeywordMetrics], List[KeywordMetrics]]:
        """
        将关键词分类为主要、次要和长尾关键词
        
        Args:
            keywords: 关键词指标列表
            
        Returns:
            Tuple: (主要关键词, 次要关键词, 长尾关键词)
        """
        # 按重要性得分和频率分类
        primary_keywords = []
        secondary_keywords = []
        long_tail_keywords = []
        
        for keyword in keywords:
            keyword_length = len(keyword.keyword)
            
            if keyword.importance_score >= 80 and keyword.frequency >= 10:
                primary_keywords.append(keyword)
            elif keyword.importance_score >= 50 or keyword.frequency >= 5:
                secondary_keywords.append(keyword)
            elif keyword_length >= 4:  # 长尾关键词通常较长
                long_tail_keywords.append(keyword)
        
        return primary_keywords[:20], secondary_keywords[:50], long_tail_keywords[:100]
    
    def _identify_brand_keywords(self, analyses: List[ContentAnalysis], competitor_name: str) -> List[str]:
        """
        识别品牌关键词
        
        Args:
            analyses: 内容分析结果列表
            competitor_name: 竞品名称
            
        Returns:
            List[str]: 品牌关键词列表
        """
        brand_keywords = set()
        
        # 添加竞品名称相关词汇
        brand_keywords.add(competitor_name)
        brand_keywords.add(competitor_name.lower())
        brand_keywords.add(competitor_name.upper())
        
        # 从标题中提取可能的品牌词
        for analysis in analyses:
            title_words = jieba.cut(analysis.title)
            for word in title_words:
                if len(word) >= 2 and word.isalpha():
                    # 检查是否可能是品牌词（出现在多个页面标题中）
                    appearances = sum(1 for a in analyses if word in a.title)
                    if appearances >= len(analyses) * 0.5:  # 出现在50%以上的页面
                        brand_keywords.add(word)
        
        return list(brand_keywords)
    
    def _analyze_content_themes(self, analyses: List[ContentAnalysis]) -> List[str]:
        """
        分析内容主题
        
        Args:
            analyses: 内容分析结果列表
            
        Returns:
            List[str]: 内容主题列表
        """
        all_topics = []
        for analysis in analyses:
            all_topics.extend(analysis.content_topics)
        
        # 统计主题频率
        topic_counter = Counter(all_topics)
        
        # 返回最常见的主题
        return [topic for topic, count in topic_counter.most_common(10)]
    
    def _extract_content_topics(self, text_content: str) -> List[str]:
        """
        从文本内容中提取主题
        
        Args:
            text_content: 文本内容
            
        Returns:
            List[str]: 主题列表
        """
        # 使用TF-IDF和聚类来识别主题
        sentences = re.split(r'[。！？.!?]', text_content)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        if len(sentences) < 3:
            return []
        
        try:
            # 分词
            processed_sentences = []
            for sentence in sentences:
                words = jieba.cut(sentence)
                words = [w for w in words if w not in self.stop_words and len(w) > 1]
                processed_sentences.append(' '.join(words))
            
            # TF-IDF向量化
            vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))
            tfidf_matrix = vectorizer.fit_transform(processed_sentences)
            
            # 聚类
            n_clusters = min(5, len(sentences) // 3)
            if n_clusters >= 2:
                kmeans = KMeans(n_clusters=n_clusters, random_state=42)
                clusters = kmeans.fit_predict(tfidf_matrix)
                
                # 提取每个聚类的关键词作为主题
                feature_names = vectorizer.get_feature_names_out()
                topics = []
                
                for i in range(n_clusters):
                    cluster_center = kmeans.cluster_centers_[i]
                    top_indices = cluster_center.argsort()[-3:][::-1]
                    topic_words = [feature_names[idx] for idx in top_indices]
                    topics.append(' '.join(topic_words))
                
                return topics
        
        except Exception as e:
            self.logger.warning(f"主题提取失败: {e}")
        
        return []
    
    def _calculate_position_score(self, keyword: str, analyses: List[ContentAnalysis]) -> float:
        """
        计算关键词位置权重得分
        
        Args:
            keyword: 关键词
            analyses: 内容分析结果列表
            
        Returns:
            float: 位置权重得分
        """
        score = 0
        
        for analysis in analyses:
            # 标题中出现
            if keyword in analysis.title:
                score += 20
            
            # Meta关键词中出现
            if keyword in analysis.meta_keywords:
                score += 15
            
            # Alt文本中出现
            if keyword in analysis.alt_text_keywords:
                score += 10
            
            # 语义关键词中出现
            if keyword in analysis.semantic_keywords:
                score += 25
        
        return min(score, 100)  # 最高100分
    
    def _calculate_importance_score(self, frequency: int, page_coverage: float, position_score: float) -> float:
        """
        计算关键词重要性得分
        
        Args:
            frequency: 出现频率
            page_coverage: 页面覆盖率
            position_score: 位置权重得分
            
        Returns:
            float: 重要性得分
        """
        # 频率得分（最高40分）
        freq_score = min(frequency * 2, 40)
        
        # 覆盖率得分（最高30分）
        coverage_score = page_coverage * 30
        
        # 位置得分（最高30分）
        pos_score = position_score * 0.3
        
        return freq_score + coverage_score + pos_score
    
    def _categorize_keyword(self, keyword: str) -> str:
        """
        对关键词进行分类
        
        Args:
            keyword: 关键词
            
        Returns:
            str: 关键词类别
        """
        for category, category_words in self.keyword_categories.items():
            for category_word in category_words:
                if category_word in keyword:
                    return category
        
        return 'general'
    
    def _load_stop_words(self) -> Set[str]:
        """
        加载停用词
        
        Returns:
            Set[str]: 停用词集合
        """
        # 基础停用词
        stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '他', '她', '它', '我们', '你们', '他们', '这个', '那个', '这些', '那些', '这里', '那里', '现在', '以后', '以前', '今天', '明天', '昨天', '时候', '时间', '地方', '什么', '怎么', '为什么', '哪里', '哪个', '多少', '几个', '第一', '第二', '可以', '应该', '需要', '想要', '喜欢', '知道', '认为', '觉得', '发现', '开始', '结束', '继续', '停止', '增加', '减少', '提高', '降低', '改变', '保持', '成为', '变成', '做', '进行', '实现', '完成', '解决', '处理', '管理', '控制', '使用', '利用', '通过', '根据', '按照', '由于', '因为', '所以', '但是', '然而', '虽然', '如果', '假如', '除非', '无论', '不管', '只要', '只有', '不仅', '而且', '或者', '还是', '以及', '包括', '特别', '尤其', '主要', '重要', '关键', '基本', '一般', '通常', '经常', '总是', '从来', '永远', '已经', '正在', '将要', '可能', '也许', '大概', '差不多', '几乎', '完全', '非常', '特别', '相当', '比较', '更加', '最', '太', '很', '挺', '还', '再', '又', '也', '都', '只', '就', '才', '还是', '或者', '和', '与', '及', '以及', '等', '等等'
        }
        
        # 添加英文停用词
        english_stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their', 'mine', 'yours', 'hers', 'ours', 'theirs'
        }
        
        stop_words.update(english_stop_words)
        
        return stop_words
    
    def _fetch_page_content(self, url: str) -> Optional[str]:
        """
        获取页面内容
        
        Args:
            url: 页面URL
            
        Returns:
            Optional[str]: 页面HTML内容
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            self.logger.error(f"获取页面内容失败 {url}: {e}")
            return None
    
    def _extract_meta_keywords(self, soup: BeautifulSoup) -> List[str]:
        """
        提取Meta关键词
        
        Args:
            soup: BeautifulSoup对象
            
        Returns:
            List[str]: Meta关键词列表
        """
        keywords = []
        
        # 提取meta keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords and meta_keywords.get('content'):
            keywords.extend([k.strip() for k in meta_keywords['content'].split(',')])
        
        # 提取meta description中的关键词
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            desc_words = jieba.cut(meta_desc['content'])
            keywords.extend([w.strip() for w in desc_words if len(w.strip()) > 1])
        
        return keywords
    
    def _extract_alt_text_keywords(self, soup: BeautifulSoup) -> List[str]:
        """
        提取图片Alt文本关键词
        
        Args:
            soup: BeautifulSoup对象
            
        Returns:
            List[str]: Alt文本关键词列表
        """
        keywords = []
        
        images = soup.find_all('img', alt=True)
        for img in images:
            alt_text = img.get('alt', '').strip()
            if alt_text:
                alt_words = jieba.cut(alt_text)
                keywords.extend([w.strip() for w in alt_words if len(w.strip()) > 1])
        
        return keywords
    
    def _calculate_content_quality_score(self, text_content: str, title: str) -> float:
        """
        计算内容质量得分
        
        Args:
            text_content: 文本内容
            title: 页面标题
            
        Returns:
            float: 内容质量得分
        """
        score = 0
        
        # 内容长度得分（最高25分）
        content_length = len(text_content)
        if content_length >= 1000:
            score += 25
        elif content_length >= 500:
            score += 20
        elif content_length >= 200:
            score += 15
        else:
            score += 10
        
        # 标题质量得分（最高25分）
        if title:
            title_length = len(title)
            if 30 <= title_length <= 60:
                score += 25
            elif 20 <= title_length <= 80:
                score += 20
            else:
                score += 10
        
        # 关键词分布得分（最高25分）
        words = jieba.cut(text_content)
        unique_words = set(w for w in words if len(w) > 1)
        total_words = len(list(jieba.cut(text_content)))
        
        if total_words > 0:
            diversity_ratio = len(unique_words) / total_words
            if diversity_ratio >= 0.6:
                score += 25
            elif diversity_ratio >= 0.4:
                score += 20
            else:
                score += 15
        
        # 结构化内容得分（最高25分）
        # 这里简化处理，实际应该检查H标签、列表等结构
        if '。' in text_content or '！' in text_content or '？' in text_content:
            score += 15
        if '：' in text_content or '；' in text_content:
            score += 10
        
        return min(score, 100)
    
    def _calculate_readability_score(self, text_content: str) -> float:
        """
        计算可读性得分
        
        Args:
            text_content: 文本内容
            
        Returns:
            float: 可读性得分
        """
        if not text_content:
            return 0
        
        # 简化的中文可读性评估
        sentences = re.split(r'[。！？.!?]', text_content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return 0
        
        # 平均句子长度
        avg_sentence_length = sum(len(s) for s in sentences) / len(sentences)
        
        # 可读性得分（基于句子长度）
        if avg_sentence_length <= 20:
            return 90
        elif avg_sentence_length <= 30:
            return 80
        elif avg_sentence_length <= 40:
            return 70
        elif avg_sentence_length <= 50:
            return 60
        else:
            return 50
    
    def _identify_keyword_gaps(self, keywords: List[KeywordMetrics]) -> List[str]:
        """
        识别关键词空白
        
        Args:
            keywords: 关键词指标列表
            
        Returns:
            List[str]: 关键词空白列表
        """
        # 分析现有关键词，找出可能的空白领域
        existing_categories = set(kw.category for kw in keywords)
        
        # 预定义的重要类别
        important_categories = ['brand', 'product', 'price', 'quality', 'comparison', 'action']
        
        gaps = []
        for category in important_categories:
            if category not in existing_categories:
                gaps.append(f"{category}类关键词缺失")
        
        # 检查长尾关键词覆盖
        long_tail_count = sum(1 for kw in keywords if len(kw.keyword) >= 4)
        if long_tail_count < len(keywords) * 0.3:
            gaps.append("长尾关键词覆盖不足")
        
        # 检查地域性关键词
        location_keywords = [kw for kw in keywords if kw.category == 'location']
        if not location_keywords:
            gaps.append("缺少地域性关键词")
        
        return gaps
    
    def _analyze_content_strategy(self, analyses: List[ContentAnalysis]) -> str:
        """
        分析内容策略
        
        Args:
            analyses: 内容分析结果列表
            
        Returns:
            str: 内容策略描述
        """
        # 分析内容特征
        avg_word_count = sum(a.word_count for a in analyses) / len(analyses)
        avg_quality_score = sum(a.content_quality_score for a in analyses) / len(analyses)
        avg_readability = sum(a.readability_score for a in analyses) / len(analyses)
        
        # 分析内容主题分布
        all_topics = []
        for analysis in analyses:
            all_topics.extend(analysis.content_topics)
        
        topic_diversity = len(set(all_topics)) / max(len(all_topics), 1)
        
        # 生成策略描述
        strategy_parts = []
        
        if avg_word_count >= 800:
            strategy_parts.append("深度内容策略")
        elif avg_word_count >= 400:
            strategy_parts.append("中等长度内容策略")
        else:
            strategy_parts.append("简洁内容策略")
        
        if avg_quality_score >= 80:
            strategy_parts.append("高质量内容导向")
        elif avg_quality_score >= 60:
            strategy_parts.append("中等质量内容")
        else:
            strategy_parts.append("基础内容质量")
        
        if topic_diversity >= 0.7:
            strategy_parts.append("多元化主题覆盖")
        elif topic_diversity >= 0.4:
            strategy_parts.append("适度主题多样性")
        else:
            strategy_parts.append("专注特定主题")
        
        return "，".join(strategy_parts)
    
    def _identify_seo_focus_areas(self, analyses: List[ContentAnalysis]) -> List[str]:
        """
        识别SEO重点领域
        
        Args:
            analyses: 内容分析结果列表
            
        Returns:
            List[str]: SEO重点领域列表
        """
        focus_areas = []
        
        # 检查标题优化
        titles_with_keywords = sum(1 for a in analyses if len(a.semantic_keywords) > 0 and any(kw in a.title for kw in a.semantic_keywords[:3]))
        if titles_with_keywords >= len(analyses) * 0.7:
            focus_areas.append("标题关键词优化")
        
        # 检查Meta关键词使用
        pages_with_meta = sum(1 for a in analyses if a.meta_keywords)
        if pages_with_meta >= len(analyses) * 0.5:
            focus_areas.append("Meta标签优化")
        
        # 检查图片优化
        pages_with_alt = sum(1 for a in analyses if a.alt_text_keywords)
        if pages_with_alt >= len(analyses) * 0.6:
            focus_areas.append("图片SEO优化")
        
        # 检查内容深度
        deep_content_pages = sum(1 for a in analyses if a.word_count >= 500)
        if deep_content_pages >= len(analyses) * 0.5:
            focus_areas.append("深度内容营销")
        
        # 检查语义关键词使用
        avg_semantic_keywords = sum(len(a.semantic_keywords) for a in analyses) / len(analyses)
        if avg_semantic_keywords >= 15:
            focus_areas.append("语义SEO优化")
        
        return focus_areas if focus_areas else ["基础SEO实施"]
    
    def _analyze_keyword_overlap(self, profiles: List[CompetitorKeywordProfile]) -> Dict[str, Any]:
        """
        分析关键词重叠情况
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Dict[str, Any]: 关键词重叠分析结果
        """
        if len(profiles) < 2:
            return {'overlap_matrix': {}, 'common_keywords': [], 'unique_keywords': {}}
        
        # 提取所有竞品的关键词
        competitor_keywords = {}
        for profile in profiles:
            all_keywords = set()
            all_keywords.update(kw.keyword for kw in profile.primary_keywords)
            all_keywords.update(kw.keyword for kw in profile.secondary_keywords)
            competitor_keywords[profile.competitor_name] = all_keywords
        
        # 计算重叠矩阵
        overlap_matrix = {}
        for i, (name1, keywords1) in enumerate(competitor_keywords.items()):
            overlap_matrix[name1] = {}
            for name2, keywords2 in competitor_keywords.items():
                if name1 != name2:
                    overlap = len(keywords1.intersection(keywords2))
                    total = len(keywords1.union(keywords2))
                    overlap_ratio = overlap / total if total > 0 else 0
                    overlap_matrix[name1][name2] = {
                        'overlap_count': overlap,
                        'overlap_ratio': overlap_ratio,
                        'common_keywords': list(keywords1.intersection(keywords2))
                    }
        
        # 找出所有竞品共同的关键词
        all_keyword_sets = list(competitor_keywords.values())
        common_keywords = set.intersection(*all_keyword_sets) if all_keyword_sets else set()
        
        # 找出每个竞品独有的关键词
        unique_keywords = {}
        for name, keywords in competitor_keywords.items():
            other_keywords = set()
            for other_name, other_kw in competitor_keywords.items():
                if other_name != name:
                    other_keywords.update(other_kw)
            unique_keywords[name] = list(keywords - other_keywords)
        
        return {
            'overlap_matrix': overlap_matrix,
            'common_keywords': list(common_keywords),
            'unique_keywords': unique_keywords
        }
    
    def _find_gap_opportunities(self, profiles: List[CompetitorKeywordProfile]) -> List[Dict[str, Any]]:
        """
        寻找关键词空白机会
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            List[Dict[str, Any]]: 空白机会列表
        """
        opportunities = []
        
        # 分析各竞品的关键词空白
        all_gaps = []
        for profile in profiles:
            all_gaps.extend(profile.keyword_gaps)
        
        # 统计最常见的空白
        gap_counter = Counter(all_gaps)
        
        for gap, count in gap_counter.most_common(10):
            opportunity = {
                'gap_type': gap,
                'affected_competitors': count,
                'opportunity_score': count / len(profiles) * 100,
                'recommendation': self._generate_gap_recommendation(gap)
            }
            opportunities.append(opportunity)
        
        return opportunities
    
    def _generate_gap_recommendation(self, gap: str) -> str:
        """
        为关键词空白生成建议
        
        Args:
            gap: 空白类型
            
        Returns:
            str: 建议内容
        """
        recommendations = {
            'brand类关键词缺失': '建议加强品牌词布局，提升品牌知名度和搜索占有率',
            'product类关键词缺失': '建议完善产品关键词策略，覆盖更多产品相关搜索需求',
            'price类关键词缺失': '建议增加价格相关关键词，吸引价格敏感用户',
            'quality类关键词缺失': '建议强化质量和品质相关关键词，提升用户信任度',
            'comparison类关键词缺失': '建议布局对比类关键词，抢占用户决策关键时刻',
            'action类关键词缺失': '建议增加行动导向关键词，提高转化率',
            '长尾关键词覆盖不足': '建议扩展长尾关键词布局，提升精准流量获取',
            '缺少地域性关键词': '建议增加本地化关键词，提升地域搜索排名'
        }
        
        return recommendations.get(gap, '建议针对此空白领域制定专门的关键词策略')
    
    def _compare_content_themes(self, profiles: List[CompetitorKeywordProfile]) -> Dict[str, Any]:
        """
        对比内容主题
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Dict[str, Any]: 主题对比结果
        """
        # 收集所有主题
        all_themes = {}
        for profile in profiles:
            all_themes[profile.competitor_name] = profile.content_themes
        
        # 找出共同主题
        theme_sets = [set(themes) for themes in all_themes.values()]
        common_themes = set.intersection(*theme_sets) if theme_sets else set()
        
        # 统计主题频率
        theme_frequency = Counter()
        for themes in all_themes.values():
            theme_frequency.update(themes)
        
        # 主题覆盖分析
        theme_coverage = {}
        for theme, freq in theme_frequency.items():
            coverage_ratio = freq / len(profiles)
            theme_coverage[theme] = {
                'frequency': freq,
                'coverage_ratio': coverage_ratio,
                'competitors': [name for name, themes in all_themes.items() if theme in themes]
            }
        
        return {
            'competitor_themes': all_themes,
            'common_themes': list(common_themes),
            'theme_coverage': theme_coverage,
            'popular_themes': [theme for theme, data in theme_coverage.items() if data['coverage_ratio'] >= 0.5]
        }
    
    def _analyze_keyword_competition(self, profiles: List[CompetitorKeywordProfile]) -> Dict[str, Any]:
        """
        分析关键词竞争强度
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Dict[str, Any]: 竞争强度分析结果
        """
        # 收集所有关键词及其使用情况
        keyword_usage = defaultdict(list)
        
        for profile in profiles:
            # 主要关键词
            for kw in profile.primary_keywords:
                keyword_usage[kw.keyword].append({
                    'competitor': profile.competitor_name,
                    'type': 'primary',
                    'importance_score': kw.importance_score
                })
            
            # 次要关键词
            for kw in profile.secondary_keywords:
                keyword_usage[kw.keyword].append({
                    'competitor': profile.competitor_name,
                    'type': 'secondary',
                    'importance_score': kw.importance_score
                })
        
        # 计算竞争强度
        competition_analysis = {}
        for keyword, usage_list in keyword_usage.items():
            competitor_count = len(usage_list)
            avg_importance = sum(u['importance_score'] for u in usage_list) / len(usage_list)
            primary_usage_count = sum(1 for u in usage_list if u['type'] == 'primary')
            
            # 竞争强度评分
            competition_score = (competitor_count * 20) + (avg_importance * 0.5) + (primary_usage_count * 10)
            
            if competition_score >= 80:
                competition_level = 'high'
            elif competition_score >= 50:
                competition_level = 'medium'
            else:
                competition_level = 'low'
            
            competition_analysis[keyword] = {
                'competitor_count': competitor_count,
                'competition_level': competition_level,
                'competition_score': min(competition_score, 100),
                'avg_importance': avg_importance,
                'primary_usage_count': primary_usage_count,
                'competitors': [u['competitor'] for u in usage_list]
            }
        
        # 按竞争强度分类
        high_competition = [kw for kw, data in competition_analysis.items() if data['competition_level'] == 'high']
        medium_competition = [kw for kw, data in competition_analysis.items() if data['competition_level'] == 'medium']
        low_competition = [kw for kw, data in competition_analysis.items() if data['competition_level'] == 'low']
        
        return {
            'keyword_competition': competition_analysis,
            'high_competition_keywords': high_competition,
            'medium_competition_keywords': medium_competition,
            'low_competition_keywords': low_competition,
            'competition_summary': {
                'total_keywords': len(competition_analysis),
                'high_competition_ratio': len(high_competition) / len(competition_analysis) if competition_analysis else 0,
                'avg_competition_score': sum(data['competition_score'] for data in competition_analysis.values()) / len(competition_analysis) if competition_analysis else 0
            }
        }
    
    def _generate_keyword_strategy_recommendations(self, profiles: List[CompetitorKeywordProfile]) -> List[Dict[str, Any]]:
        """
        生成关键词策略建议
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            List[Dict[str, Any]]: 策略建议列表
        """
        recommendations = []
        
        # 分析竞品策略特点
        strategy_analysis = self._analyze_competitor_strategies(profiles)
        
        # 基于分析结果生成建议
        
        # 1. 关键词布局建议
        if strategy_analysis['avg_primary_keywords'] < 10:
            recommendations.append({
                'category': '关键词布局',
                'priority': 'high',
                'title': '扩展核心关键词布局',
                'description': '竞品核心关键词数量较少，建议扩展更多高价值关键词',
                'actions': [
                    '识别行业核心关键词',
                    '分析用户搜索意图',
                    '制定关键词优先级',
                    '逐步扩展关键词覆盖'
                ]
            })
        
        # 2. 长尾关键词建议
        if strategy_analysis['avg_long_tail_ratio'] < 0.3:
            recommendations.append({
                'category': '长尾关键词',
                'priority': 'medium',
                'title': '加强长尾关键词策略',
                'description': '竞品长尾关键词覆盖不足，存在流量获取机会',
                'actions': [
                    '挖掘长尾关键词机会',
                    '创建针对性内容',
                    '优化页面结构',
                    '提升长尾词排名'
                ]
            })
        
        # 3. 内容策略建议
        content_strategies = [p.content_strategy for p in profiles]
        if '深度内容策略' not in ' '.join(content_strategies):
            recommendations.append({
                'category': '内容策略',
                'priority': 'high',
                'title': '实施深度内容营销',
                'description': '竞品内容深度不足，可通过高质量内容建立优势',
                'actions': [
                    '制定内容营销计划',
                    '创建深度专业内容',
                    '建立内容更新机制',
                    '优化内容SEO表现'
                ]
            })
        
        # 4. 品牌关键词建议
        brand_keyword_counts = [len(p.brand_keywords) for p in profiles]
        if sum(brand_keyword_counts) / len(brand_keyword_counts) < 5:
            recommendations.append({
                'category': '品牌建设',
                'priority': 'medium',
                'title': '强化品牌关键词布局',
                'description': '竞品品牌关键词布局较弱，可加强品牌词占有率',
                'actions': [
                    '完善品牌关键词体系',
                    '提升品牌词搜索排名',
                    '加强品牌内容建设',
                    '监控品牌词表现'
                ]
            })
        
        # 5. 差异化策略建议
        recommendations.append({
            'category': '差异化竞争',
            'priority': 'high',
            'title': '制定差异化关键词策略',
            'description': '基于竞品分析，在薄弱环节建立关键词优势',
            'actions': [
                '识别竞品关键词空白',
                '开发独特关键词组合',
                '创建差异化内容',
                '建立竞争壁垒'
            ]
        })
        
        return recommendations
    
    def _analyze_competitor_strategies(self, profiles: List[CompetitorKeywordProfile]) -> Dict[str, Any]:
        """
        分析竞品策略特征
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Dict[str, Any]: 策略特征分析
        """
        if not profiles:
            return {}
        
        # 计算平均指标
        avg_primary_keywords = sum(len(p.primary_keywords) for p in profiles) / len(profiles)
        avg_secondary_keywords = sum(len(p.secondary_keywords) for p in profiles) / len(profiles)
        avg_long_tail_keywords = sum(len(p.long_tail_keywords) for p in profiles) / len(profiles)
        
        total_keywords = avg_primary_keywords + avg_secondary_keywords + avg_long_tail_keywords
        avg_long_tail_ratio = avg_long_tail_keywords / total_keywords if total_keywords > 0 else 0
        
        return {
            'avg_primary_keywords': avg_primary_keywords,
            'avg_secondary_keywords': avg_secondary_keywords,
            'avg_long_tail_keywords': avg_long_tail_keywords,
            'avg_long_tail_ratio': avg_long_tail_ratio,
            'total_competitors': len(profiles)
        }
    
    def _generate_comparison_summary(self, profiles: List[CompetitorKeywordProfile]) -> str:
        """
        生成对比分析摘要
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            str: 对比分析摘要
        """
        if not profiles:
            return "暂无竞品数据可供分析。"
        
        # 统计基本信息
        total_competitors = len(profiles)
        avg_primary = sum(len(p.primary_keywords) for p in profiles) / total_competitors
        avg_themes = sum(len(p.content_themes) for p in profiles) / total_competitors
        
        # 找出最强竞品
        best_competitor = max(profiles, key=lambda p: len(p.primary_keywords) + len(p.secondary_keywords))
        
        summary = f"""
本次关键词分析共涵盖{total_competitors}个竞品，通过深度分析其关键词策略、内容主题和SEO重点，
发现以下关键洞察：

**竞品概况：**
- 平均核心关键词数量：{avg_primary:.1f}个
- 平均内容主题数量：{avg_themes:.1f}个
- 关键词策略最完善：{best_competitor.competitor_name}

**主要发现：**
- 竞品在关键词布局上存在明显差异，为差异化竞争提供了机会
- 长尾关键词和地域性关键词普遍覆盖不足
- 内容营销策略有待加强，深度内容较少

**战略建议：**
建议重点关注竞品薄弱环节，通过精准的关键词策略和高质量内容营销建立竞争优势。
"""
        
        return summary
    
    def _create_keyword_visualizations(self, profiles: List[CompetitorKeywordProfile], 
                                     comparison_results: Dict[str, Any]) -> List[str]:
        """
        创建关键词分析可视化图表
        
        Args:
            profiles: 竞品关键词画像列表
            comparison_results: 对比分析结果
            
        Returns:
            List[str]: 图表文件路径列表
        """
        chart_paths = []
        
        try:
            # 1. 关键词数量对比图
            chart_path = self._create_keyword_count_chart(profiles)
            if chart_path:
                chart_paths.append(chart_path)
            
            # 2. 关键词重叠热力图
            chart_path = self._create_overlap_heatmap(comparison_results.get('keyword_overlap', {}))
            if chart_path:
                chart_paths.append(chart_path)
            
            # 3. 内容主题分布图
            chart_path = self._create_theme_distribution_chart(comparison_results.get('theme_comparison', {}))
            if chart_path:
                chart_paths.append(chart_path)
            
            # 4. 关键词竞争强度分析图
            chart_path = self._create_competition_analysis_chart(comparison_results.get('competition_analysis', {}))
            if chart_path:
                chart_paths.append(chart_path)
            
            # 5. 词云图
            chart_path = self._create_keyword_wordcloud(profiles)
            if chart_path:
                chart_paths.append(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建可视化图表失败: {e}")
        
        return chart_paths
    
    def _create_keyword_count_chart(self, profiles: List[CompetitorKeywordProfile]) -> Optional[str]:
        """
        创建关键词数量对比图
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Optional[str]: 图表文件路径
        """
        try:
            # 准备数据
            competitors = [p.competitor_name for p in profiles]
            primary_counts = [len(p.primary_keywords) for p in profiles]
            secondary_counts = [len(p.secondary_keywords) for p in profiles]
            long_tail_counts = [len(p.long_tail_keywords) for p in profiles]
            
            # 创建图表
            fig, ax = plt.subplots(figsize=(12, 6))
            
            x = np.arange(len(competitors))
            width = 0.25
            
            ax.bar(x - width, primary_counts, width, label='核心关键词', color='#FF6B6B')
            ax.bar(x, secondary_counts, width, label='次要关键词', color='#4ECDC4')
            ax.bar(x + width, long_tail_counts, width, label='长尾关键词', color='#45B7D1')
            
            ax.set_xlabel('竞品')
            ax.set_ylabel('关键词数量')
            ax.set_title('竞品关键词数量对比')
            ax.set_xticks(x)
            ax.set_xticklabels(competitors, rotation=45, ha='right')
            ax.legend()
            
            plt.tight_layout()
            
            # 保存图表
            chart_path = self.output_dir / 'keyword_count_comparison.png'
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return str(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建关键词数量对比图失败: {e}")
            return None
    
    def _create_overlap_heatmap(self, overlap_data: Dict[str, Any]) -> Optional[str]:
        """
        创建关键词重叠热力图
        
        Args:
            overlap_data: 关键词重叠数据
            
        Returns:
            Optional[str]: 图表文件路径
        """
        try:
            if not overlap_data or 'overlap_matrix' not in overlap_data:
                return None
            
            overlap_matrix = overlap_data['overlap_matrix']
            if not overlap_matrix:
                return None
            
            # 准备数据
            competitors = list(overlap_matrix.keys())
            matrix_data = []
            
            for comp1 in competitors:
                row = []
                for comp2 in competitors:
                    if comp1 == comp2:
                        row.append(1.0)  # 自己与自己100%重叠
                    elif comp2 in overlap_matrix[comp1]:
                        row.append(overlap_matrix[comp1][comp2]['overlap_ratio'])
                    else:
                        row.append(0.0)
                matrix_data.append(row)
            
            # 创建热力图
            fig, ax = plt.subplots(figsize=(10, 8))
            
            im = ax.imshow(matrix_data, cmap='YlOrRd', aspect='auto')
            
            # 设置标签
            ax.set_xticks(np.arange(len(competitors)))
            ax.set_yticks(np.arange(len(competitors)))
            ax.set_xticklabels(competitors, rotation=45, ha='right')
            ax.set_yticklabels(competitors)
            
            # 添加数值标注
            for i in range(len(competitors)):
                for j in range(len(competitors)):
                    text = ax.text(j, i, f'{matrix_data[i][j]:.2f}',
                                 ha="center", va="center", color="black" if matrix_data[i][j] < 0.5 else "white")
            
            ax.set_title('竞品关键词重叠热力图')
            
            # 添加颜色条
            cbar = plt.colorbar(im)
            cbar.set_label('重叠比例')
            
            plt.tight_layout()
            
            # 保存图表
            chart_path = self.output_dir / 'keyword_overlap_heatmap.png'
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return str(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建关键词重叠热力图失败: {e}")
            return None
    
    def _create_theme_distribution_chart(self, theme_data: Dict[str, Any]) -> Optional[str]:
        """
        创建内容主题分布图
        
        Args:
            theme_data: 主题分析数据
            
        Returns:
            Optional[str]: 图表文件路径
        """
        try:
            if not theme_data or 'theme_coverage' not in theme_data:
                return None
            
            theme_coverage = theme_data['theme_coverage']
            if not theme_coverage:
                return None
            
            # 准备数据
            themes = list(theme_coverage.keys())[:10]  # 取前10个主题
            frequencies = [theme_coverage[theme]['frequency'] for theme in themes]
            coverage_ratios = [theme_coverage[theme]['coverage_ratio'] for theme in themes]
            
            # 创建双轴图表
            fig, ax1 = plt.subplots(figsize=(12, 6))
            
            color = '#FF6B6B'
            ax1.set_xlabel('内容主题')
            ax1.set_ylabel('出现频次', color=color)
            bars1 = ax1.bar(themes, frequencies, color=color, alpha=0.7)
            ax1.tick_params(axis='y', labelcolor=color)
            ax1.set_xticklabels(themes, rotation=45, ha='right')
            
            ax2 = ax1.twinx()
            color = '#4ECDC4'
            ax2.set_ylabel('覆盖比例', color=color)
            line = ax2.plot(themes, coverage_ratios, color=color, marker='o', linewidth=2, markersize=6)
            ax2.tick_params(axis='y', labelcolor=color)
            ax2.set_ylim(0, 1)
            
            plt.title('内容主题分布分析')
            plt.tight_layout()
            
            # 保存图表
            chart_path = self.output_dir / 'theme_distribution.png'
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return str(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建主题分布图失败: {e}")
            return None
    
    def _create_competition_analysis_chart(self, competition_data: Dict[str, Any]) -> Optional[str]:
        """
        创建关键词竞争强度分析图
        
        Args:
            competition_data: 竞争分析数据
            
        Returns:
            Optional[str]: 图表文件路径
        """
        try:
            if not competition_data or 'competition_summary' not in competition_data:
                return None
            
            summary = competition_data['competition_summary']
            high_keywords = competition_data.get('high_competition_keywords', [])
            medium_keywords = competition_data.get('medium_competition_keywords', [])
            low_keywords = competition_data.get('low_competition_keywords', [])
            
            # 准备数据
            categories = ['高竞争', '中竞争', '低竞争']
            counts = [len(high_keywords), len(medium_keywords), len(low_keywords)]
            colors = ['#FF6B6B', '#FFD93D', '#6BCF7F']
            
            # 创建饼图
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
            
            # 饼图
            wedges, texts, autotexts = ax1.pie(counts, labels=categories, colors=colors, autopct='%1.1f%%', startangle=90)
            ax1.set_title('关键词竞争强度分布')
            
            # 柱状图
            bars = ax2.bar(categories, counts, color=colors)
            ax2.set_ylabel('关键词数量')
            ax2.set_title('各竞争级别关键词数量')
            
            # 添加数值标注
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{count}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # 保存图表
            chart_path = self.output_dir / 'competition_analysis.png'
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return str(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建竞争分析图失败: {e}")
            return None
    
    def _create_keyword_wordcloud(self, profiles: List[CompetitorKeywordProfile]) -> Optional[str]:
        """
        创建关键词词云图
        
        Args:
            profiles: 竞品关键词画像列表
            
        Returns:
            Optional[str]: 图表文件路径
        """
        try:
            # 收集所有关键词
            all_keywords = {}
            
            for profile in profiles:
                # 主要关键词权重更高
                for kw in profile.primary_keywords:
                    all_keywords[kw.keyword] = all_keywords.get(kw.keyword, 0) + kw.importance_score * 2
                
                # 次要关键词
                for kw in profile.secondary_keywords:
                    all_keywords[kw.keyword] = all_keywords.get(kw.keyword, 0) + kw.importance_score
                
                # 长尾关键词
                for kw in profile.long_tail_keywords:
                    all_keywords[kw.keyword] = all_keywords.get(kw.keyword, 0) + kw.importance_score * 0.5
            
            if not all_keywords:
                return None
            
            # 创建词云
            wordcloud = WordCloud(
                width=1200,
                height=600,
                background_color='white',
                font_path='simhei.ttf',  # 中文字体
                max_words=100,
                colormap='viridis',
                relative_scaling=0.5,
                random_state=42
            ).generate_from_frequencies(all_keywords)
            
            # 创建图表
            fig, ax = plt.subplots(figsize=(15, 8))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            ax.set_title('竞品关键词词云图', fontsize=16, pad=20)
            
            plt.tight_layout()
            
            # 保存图表
            chart_path = self.output_dir / 'keyword_wordcloud.png'
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return str(chart_path)
        
        except Exception as e:
            self.logger.error(f"创建词云图失败: {e}")
            return None
    
    def _generate_report_content(self, profiles: List[CompetitorKeywordProfile], 
                               comparison_results: Dict[str, Any], 
                               chart_paths: List[str]) -> str:
        """
        生成报告内容
        
        Args:
            profiles: 竞品关键词画像列表
            comparison_results: 对比分析结果
            chart_paths: 图表文件路径列表
            
        Returns:
            str: 报告内容
        """
        timestamp = datetime.now().strftime('%Y年%m月%d日 %H:%M')
        
        report = f"""
# 竞品关键词分析报告

**生成时间：** {timestamp}  
**分析竞品数量：** {len(profiles)}个  
**分析维度：** 关键词策略、内容主题、竞争强度、优化机会

---

## 执行摘要

{comparison_results.get('analysis_summary', '暂无摘要信息')}

---

## 竞品关键词画像

"""
        
        # 添加各竞品详细分析
        for i, profile in enumerate(profiles, 1):
            report += f"""
### {i}. {profile.competitor_name} ({profile.domain})

**关键词布局：**
- 核心关键词：{len(profile.primary_keywords)}个
- 次要关键词：{len(profile.secondary_keywords)}个
- 长尾关键词：{len(profile.long_tail_keywords)}个

**内容策略：** {profile.content_strategy}

**SEO重点：** {', '.join(profile.seo_focus_areas)}

**品牌关键词：** {', '.join(profile.brand_keywords[:5])}{'...' if len(profile.brand_keywords) > 5 else ''}

**主要内容主题：**
{chr(10).join(f'- {theme}' for theme in profile.content_themes[:5])}

**关键词空白：**
{chr(10).join(f'- {gap}' for gap in profile.keyword_gaps)}

**核心关键词TOP10：**
{chr(10).join(f'- {kw.keyword} (重要性: {kw.importance_score:.1f}, 类别: {kw.category})' for kw in profile.primary_keywords[:10])}

---

"""
        
        # 添加对比分析结果
        report += """
## 竞品对比分析

### 关键词重叠分析

"""
        
        overlap_data = comparison_results.get('keyword_overlap', {})
        if overlap_data.get('common_keywords'):
            report += f"**共同关键词：** {', '.join(overlap_data['common_keywords'][:10])}{'...' if len(overlap_data['common_keywords']) > 10 else ''}\n\n"
        
        if overlap_data.get('unique_keywords'):
            report += "**独有关键词：**\n"
            for competitor, unique_kws in overlap_data['unique_keywords'].items():
                report += f"- {competitor}: {', '.join(unique_kws[:5])}{'...' if len(unique_kws) > 5 else ''}\n"
            report += "\n"
        
        # 添加竞争强度分析
        competition_data = comparison_results.get('competition_analysis', {})
        if competition_data:
            summary = competition_data.get('competition_summary', {})
            report += f"""
### 关键词竞争强度

- **总关键词数：** {summary.get('total_keywords', 0)}个
- **高竞争关键词比例：** {summary.get('high_competition_ratio', 0)*100:.1f}%
- **平均竞争强度：** {summary.get('avg_competition_score', 0):.1f}分

**高竞争关键词：** {', '.join(competition_data.get('high_competition_keywords', [])[:10])}

**低竞争机会关键词：** {', '.join(competition_data.get('low_competition_keywords', [])[:10])}

"""
        
        # 添加空白机会分析
        gap_opportunities = comparison_results.get('gap_opportunities', [])
        if gap_opportunities:
            report += "### 关键词空白机会\n\n"
            for opportunity in gap_opportunities[:5]:
                report += f"""
**{opportunity['gap_type']}**
- 影响竞品数：{opportunity['affected_competitors']}个
- 机会评分：{opportunity['opportunity_score']:.1f}分
- 建议：{opportunity['recommendation']}

"""
        
        # 添加策略建议
        recommendations = comparison_results.get('strategy_recommendations', [])
        if recommendations:
            report += "## 策略建议\n\n"
            for rec in recommendations:
                report += f"""
### {rec['title']} ({rec['priority'].upper()})

**类别：** {rec['category']}  
**描述：** {rec['description']}

**行动计划：**
{chr(10).join(f'1. {action}' for action in rec['actions'])}

---

"""
        
        # 添加图表引用
        if chart_paths:
            report += "## 数据可视化\n\n"
            chart_names = {
                'keyword_count_comparison.png': '关键词数量对比图',
                'keyword_overlap_heatmap.png': '关键词重叠热力图',
                'theme_distribution.png': '内容主题分布图',
                'competition_analysis.png': '竞争强度分析图',
                'keyword_wordcloud.png': '关键词词云图'
            }
            
            for chart_path in chart_paths:
                chart_name = Path(chart_path).name
                display_name = chart_names.get(chart_name, chart_name)
                report += f"- {display_name}: `{chart_path}`\n"
        
        report += f"""

---

## 附录

**分析方法说明：**
- 关键词提取：基于TF-IDF和语义分析
- 重要性评分：综合频率、位置权重和页面覆盖率
- 竞争强度：基于关键词使用频率和竞品数量
- 内容主题：使用聚类算法识别主要话题

**数据来源：** 竞品网站公开内容  
**分析工具：** 智能关键词分析器 v1.0  
**报告生成时间：** {timestamp}

*本报告仅供内部参考，请勿外传。*
"""
        
        return report
    
    def _generate_excel_report(self, profiles: List[CompetitorKeywordProfile], 
                             comparison_results: Dict[str, Any]) -> str:
        """
        生成Excel格式的数据报告
        
        Args:
            profiles: 竞品关键词画像列表
            comparison_results: 对比分析结果
            
        Returns:
            str: Excel文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        excel_path = self.output_dir / f"keyword_analysis_data_{timestamp}.xlsx"
        
        try:
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                # 1. 竞品概览表
                overview_data = []
                for profile in profiles:
                    overview_data.append({
                        '竞品名称': profile.competitor_name,
                        '域名': profile.domain,
                        '核心关键词数': len(profile.primary_keywords),
                        '次要关键词数': len(profile.secondary_keywords),
                        '长尾关键词数': len(profile.long_tail_keywords),
                        '品牌关键词数': len(profile.brand_keywords),
                        '内容主题数': len(profile.content_themes),
                        '内容策略': profile.content_strategy,
                        'SEO重点': ', '.join(profile.seo_focus_areas)
                    })
                
                overview_df = pd.DataFrame(overview_data)
                overview_df.to_excel(writer, sheet_name='竞品概览', index=False)
                
                # 2. 关键词详情表
                keyword_data = []
                for profile in profiles:
                    # 核心关键词
                    for kw in profile.primary_keywords:
                        keyword_data.append({
                            '竞品名称': profile.competitor_name,
                            '关键词': kw.keyword,
                            '类型': '核心关键词',
                            '频率': kw.frequency,
                            '密度': f"{kw.density:.2f}%",
                            '重要性得分': f"{kw.importance_score:.1f}",
                            '位置得分': f"{kw.position_score:.1f}",
                            '类别': kw.category
                        })
                    
                    # 次要关键词（取前20个）
                    for kw in profile.secondary_keywords[:20]:
                        keyword_data.append({
                            '竞品名称': profile.competitor_name,
                            '关键词': kw.keyword,
                            '类型': '次要关键词',
                            '频率': kw.frequency,
                            '密度': f"{kw.density:.2f}%",
                            '重要性得分': f"{kw.importance_score:.1f}",
                            '位置得分': f"{kw.position_score:.1f}",
                            '类别': kw.category
                        })
                
                keyword_df = pd.DataFrame(keyword_data)
                keyword_df.to_excel(writer, sheet_name='关键词详情', index=False)
                
                # 3. 竞争分析表
                competition_data = comparison_results.get('competition_analysis', {})
                if competition_data and 'keyword_competition' in competition_data:
                    comp_data = []
                    for keyword, data in competition_data['keyword_competition'].items():
                        comp_data.append({
                            '关键词': keyword,
                            '竞争对手数': data['competitor_count'],
                            '竞争级别': data['competition_level'],
                            '竞争得分': f"{data['competition_score']:.1f}",
                            '平均重要性': f"{data['avg_importance']:.1f}",
                            '核心使用次数': data['primary_usage_count'],
                            '使用竞品': ', '.join(data['competitors'])
                        })
                    
                    comp_df = pd.DataFrame(comp_data)
                    comp_df.to_excel(writer, sheet_name='竞争分析', index=False)
                
                # 4. 机会分析表
                gap_opportunities = comparison_results.get('gap_opportunities', [])
                if gap_opportunities:
                    gap_data = []
                    for opportunity in gap_opportunities:
                        gap_data.append({
                            '空白类型': opportunity['gap_type'],
                            '影响竞品数': opportunity['affected_competitors'],
                            '机会评分': f"{opportunity['opportunity_score']:.1f}",
                            '建议': opportunity['recommendation']
                        })
                    
                    gap_df = pd.DataFrame(gap_data)
                    gap_df.to_excel(writer, sheet_name='机会分析', index=False)
            
            self.logger.info(f"Excel报告已生成: {excel_path}")
            return str(excel_path)
        
        except Exception as e:
            self.logger.error(f"生成Excel报告失败: {e}")
            return ""


def main():
    """
    主函数 - 演示关键词分析器的使用
    """
    # 创建分析器实例
    analyzer = IntelligentKeywordAnalyzer()
    
    # 示例HTML内容（实际使用时应该从爬虫获取）
    sample_html = """
    <html>
    <head>
        <title>优质产品解决方案 - 专业服务提供商</title>
        <meta name="keywords" content="产品解决方案,专业服务,技术支持,客户服务">
        <meta name="description" content="我们提供优质的产品解决方案和专业服务，致力于为客户创造价值">
    </head>
    <body>
        <h1>专业产品解决方案</h1>
        <p>我们是一家专注于提供优质产品和专业服务的公司。我们的产品解决方案涵盖多个领域，包括技术咨询、系统集成、运维支持等。</p>
        <h2>我们的服务</h2>
        <p>技术咨询：为客户提供专业的技术咨询服务，帮助客户解决技术难题。</p>
        <p>系统集成：提供完整的系统集成解决方案，确保系统稳定运行。</p>
        <p>运维支持：7x24小时运维支持服务，保障客户业务连续性。</p>
        <img src="product.jpg" alt="优质产品展示图">
        <img src="service.jpg" alt="专业服务团队">
    </body>
    </html>
    """
    
    try:
        # 分析单个竞品
        print("开始分析竞品关键词...")
        profile = analyzer.analyze_competitor_keywords(
            url="https://example-competitor.com",
            html_content=sample_html
        )
        
        print(f"\n竞品: {profile.competitor_name}")
        print(f"核心关键词数量: {len(profile.primary_keywords)}")
        print(f"内容策略: {profile.content_strategy}")
        print(f"SEO重点: {', '.join(profile.seo_focus_areas)}")
        
        # 显示核心关键词
        print("\n核心关键词TOP5:")
        for i, kw in enumerate(profile.primary_keywords[:5], 1):
            print(f"{i}. {kw.keyword} (重要性: {kw.importance_score:.1f}, 类别: {kw.category})")
        
        # 对比分析（需要多个竞品）
        profiles = [profile]  # 实际使用时应该有多个竞品
        
        print("\n开始对比分析...")
        comparison_results = analyzer.compare_keyword_strategies(profiles)
        
        # 生成报告
        print("\n生成分析报告...")
        report_path = analyzer.generate_keyword_report(profiles, comparison_results)
        
        print(f"\n关键词分析完成！")
        print(f"报告文件: {report_path}")
        print(f"输出目录: {analyzer.output_dir}")
        
    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()