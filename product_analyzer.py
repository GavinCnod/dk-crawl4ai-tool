#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
产品信息分析器
功能：从网页内容中提取结构化的产品信息，用于竞品分析
作者：AI助手
"""

import re
import json
from typing import Dict, List, Optional, Union
from dataclasses import dataclass, asdict
from decimal import Decimal
import logging

@dataclass
class ProductInfo:
    """
    产品信息数据结构
    """
    name: str = ""
    price: str = ""
    original_price: str = ""
    currency: str = ""
    description: str = ""
    short_description: str = ""
    specifications: Dict[str, str] = None
    features: List[str] = None
    images: List[str] = None
    categories: List[str] = None
    tags: List[str] = None
    brand: str = ""
    model: str = ""
    sku: str = ""
    availability: str = ""
    stock_status: str = ""
    rating: float = 0.0
    review_count: int = 0
    reviews: List[Dict] = None
    url: str = ""
    
    def __post_init__(self):
        if self.specifications is None:
            self.specifications = {}
        if self.features is None:
            self.features = []
        if self.images is None:
            self.images = []
        if self.categories is None:
            self.categories = []
        if self.tags is None:
            self.tags = []
        if self.reviews is None:
            self.reviews = []

class ProductAnalyzer:
    """
    产品信息分析器类
    从网页内容中智能提取产品相关信息
    """
    
    def __init__(self):
        """
        初始化产品分析器
        """
        self.logger = logging.getLogger(__name__)
        
        # 价格相关的正则表达式模式
        self.price_patterns = [
            r'[¥$€£]\s*([\d,]+(?:\.\d{2})?)',  # 货币符号在前
            r'([\d,]+(?:\.\d{2})?)\s*[¥$€£]',  # 货币符号在后
            r'价格[：:]\s*[¥$€£]?\s*([\d,]+(?:\.\d{2})?)',  # 中文价格标识
            r'Price[：:]\s*[¥$€£]?\s*([\d,]+(?:\.\d{2})?)',  # 英文价格标识
            r'([\d,]+(?:\.\d{2})?)\s*元',  # 人民币
            r'([\d,]+(?:\.\d{2})?)\s*USD',  # 美元
        ]
        
        # 产品名称相关的模式
        self.name_patterns = [
            r'# (.+?)\n',  # Markdown标题
            r'## (.+?)\n',  # 二级标题
            r'产品名称[：:]\s*(.+?)\n',  # 中文产品名称
            r'Product Name[：:]\s*(.+?)\n',  # 英文产品名称
            r'标题[：:]\s*(.+?)\n',  # 标题
        ]
        
        # 规格参数相关的模式
        self.spec_patterns = [
            r'([^\n]+?)[：:]\s*([^\n]+?)\n',  # 通用键值对
            r'\*\*([^*]+?)\*\*[：:]?\s*([^\n]+?)\n',  # Markdown粗体键值对
            r'- ([^:：]+)[：:]\s*([^\n]+?)\n',  # 列表形式的键值对
        ]
        
        # 特性关键词
        self.feature_keywords = [
            '特点', '特性', '功能', '优势', '亮点',
            'features', 'benefits', 'highlights', 'advantages'
        ]
        
        # 规格关键词
        self.spec_keywords = [
            '规格', '参数', '技术参数', '产品参数', '详细参数',
            'specifications', 'parameters', 'specs', 'details'
        ]
    
    def extract_product_info(self, content: str, url: str = "") -> ProductInfo:
        """
        从内容中提取产品信息
        
        Args:
            content: 网页内容（Markdown格式）
            url: 产品页面URL
            
        Returns:
            ProductInfo: 提取到的产品信息
        """
        product = ProductInfo(url=url)
        
        try:
            # 提取产品名称
            product.name = self._extract_product_name(content)
            
            # 提取价格信息
            price_info = self._extract_price_info(content)
            product.price = price_info.get('price', '')
            product.original_price = price_info.get('original_price', '')
            product.currency = price_info.get('currency', '')
            
            # 提取描述信息
            product.description = self._extract_description(content)
            product.short_description = self._extract_short_description(content)
            
            # 提取规格参数
            product.specifications = self._extract_specifications(content)
            
            # 提取产品特性
            product.features = self._extract_features(content)
            
            # 提取图片链接
            product.images = self._extract_images(content)
            
            # 提取分类和标签
            product.categories = self._extract_categories(content)
            product.tags = self._extract_tags(content)
            
            # 提取品牌和型号
            brand_model = self._extract_brand_model(content)
            product.brand = brand_model.get('brand', '')
            product.model = brand_model.get('model', '')
            
            # 提取库存状态
            product.availability = self._extract_availability(content)
            
            # 提取评价信息
            review_info = self._extract_review_info(content)
            product.rating = review_info.get('rating', 0.0)
            product.review_count = review_info.get('count', 0)
            product.reviews = review_info.get('reviews', [])
            
            self.logger.info(f"成功提取产品信息: {product.name}")
            
        except Exception as e:
            self.logger.error(f"提取产品信息时出错: {e}")
        
        return product
    
    def _extract_product_name(self, content: str) -> str:
        """
        提取产品名称
        
        Args:
            content: 网页内容
            
        Returns:
            str: 产品名称
        """
        for pattern in self.name_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # 清理名称中的特殊字符
                name = re.sub(r'[\[\](){}]', '', name)
                if len(name) > 3 and len(name) < 100:  # 合理的名称长度
                    return name
        
        # 如果没有找到，尝试从第一行提取
        lines = content.split('\n')
        for line in lines[:5]:  # 检查前5行
            line = line.strip().lstrip('#').strip()
            if line and len(line) > 3 and len(line) < 100:
                return line
        
        return "未知产品"
    
    def _extract_price_info(self, content: str) -> Dict[str, str]:
        """
        提取价格信息
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 包含价格、原价、货币等信息
        """
        price_info = {'price': '', 'original_price': '', 'currency': ''}
        
        prices = []
        for pattern in self.price_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                # 清理价格字符串
                price = re.sub(r'[,\s]', '', str(match))
                try:
                    price_value = float(price)
                    prices.append((price_value, match))
                except ValueError:
                    continue
        
        if prices:
            # 按价格排序，通常最高价是原价，最低价是现价
            prices.sort()
            
            if len(prices) >= 2:
                price_info['price'] = str(prices[0][1])  # 最低价作为现价
                price_info['original_price'] = str(prices[-1][1])  # 最高价作为原价
            else:
                price_info['price'] = str(prices[0][1])
            
            # 尝试识别货币类型
            if '¥' in content or '元' in content:
                price_info['currency'] = 'CNY'
            elif '$' in content or 'USD' in content:
                price_info['currency'] = 'USD'
            elif '€' in content:
                price_info['currency'] = 'EUR'
            elif '£' in content:
                price_info['currency'] = 'GBP'
        
        return price_info
    
    def _extract_description(self, content: str) -> str:
        """
        提取产品描述
        
        Args:
            content: 网页内容
            
        Returns:
            str: 产品描述
        """
        # 查找描述相关的段落
        desc_patterns = [
            r'产品描述[：:]\s*([\s\S]*?)(?=\n\n|\n#|$)',
            r'Product Description[：:]\s*([\s\S]*?)(?=\n\n|\n#|$)',
            r'描述[：:]\s*([\s\S]*?)(?=\n\n|\n#|$)',
            r'简介[：:]\s*([\s\S]*?)(?=\n\n|\n#|$)',
        ]
        
        for pattern in desc_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                desc = match.group(1).strip()
                # 清理描述文本
                desc = re.sub(r'\n+', ' ', desc)
                desc = re.sub(r'\s+', ' ', desc)
                if len(desc) > 20:  # 确保描述有足够的内容
                    return desc
        
        # 如果没有找到专门的描述，提取第一个较长的段落
        paragraphs = content.split('\n\n')
        for para in paragraphs:
            para = para.strip()
            if len(para) > 50 and not para.startswith('#'):
                # 清理段落
                para = re.sub(r'\n+', ' ', para)
                para = re.sub(r'\s+', ' ', para)
                return para[:500]  # 限制长度
        
        return ""
    
    def _extract_short_description(self, content: str) -> str:
        """
        提取产品简短描述
        
        Args:
            content: 网页内容
            
        Returns:
            str: 简短描述
        """
        desc = self._extract_description(content)
        if desc:
            # 提取第一句话作为简短描述
            sentences = re.split(r'[。！？.!?]', desc)
            if sentences:
                short_desc = sentences[0].strip()
                if len(short_desc) > 10:
                    return short_desc
        return ""
    
    def _extract_specifications(self, content: str) -> Dict[str, str]:
        """
        提取产品规格参数
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 规格参数字典
        """
        specs = {}
        
        # 查找规格参数部分
        spec_section = self._find_section_by_keywords(content, self.spec_keywords)
        
        if spec_section:
            # 在规格部分提取键值对
            for pattern in self.spec_patterns:
                matches = re.findall(pattern, spec_section, re.IGNORECASE)
                for key, value in matches:
                    key = key.strip().rstrip('：:')
                    value = value.strip()
                    if key and value and len(key) < 50 and len(value) < 200:
                        specs[key] = value
        
        # 如果规格部分没有找到足够信息，在整个内容中查找
        if len(specs) < 3:
            common_spec_keys = [
                '尺寸', '重量', '材质', '颜色', '型号', '品牌',
                'size', 'weight', 'material', 'color', 'model', 'brand',
                '功率', '电压', '容量', '速度', '温度',
                'power', 'voltage', 'capacity', 'speed', 'temperature'
            ]
            
            for key in common_spec_keys:
                pattern = rf'{key}[：:]\s*([^\n]+?)\n'
                match = re.search(pattern, content, re.IGNORECASE)
                if match:
                    specs[key] = match.group(1).strip()
        
        return specs
    
    def _extract_features(self, content: str) -> List[str]:
        """
        提取产品特性
        
        Args:
            content: 网页内容
            
        Returns:
            List[str]: 特性列表
        """
        features = []
        
        # 查找特性部分
        feature_section = self._find_section_by_keywords(content, self.feature_keywords)
        
        if feature_section:
            # 提取列表项
            list_patterns = [
                r'- (.+?)\n',  # Markdown列表
                r'\* (.+?)\n',  # 星号列表
                r'\d+\. (.+?)\n',  # 数字列表
                r'• (.+?)\n',  # 项目符号列表
            ]
            
            for pattern in list_patterns:
                matches = re.findall(pattern, feature_section)
                for match in matches:
                    feature = match.strip()
                    if len(feature) > 5 and len(feature) < 200:
                        features.append(feature)
        
        # 去重并限制数量
        features = list(dict.fromkeys(features))  # 去重保持顺序
        return features[:10]  # 最多返回10个特性
    
    def _extract_images(self, content: str) -> List[str]:
        """
        提取图片链接
        
        Args:
            content: 网页内容
            
        Returns:
            List[str]: 图片链接列表
        """
        images = []
        
        # Markdown图片格式
        img_pattern = r'!\[([^\]]*)\]\(([^\)]+)\)'
        matches = re.findall(img_pattern, content)
        
        for alt_text, url in matches:
            if url and not url.startswith('data:'):  # 排除base64图片
                images.append(url)
        
        return images
    
    def _extract_categories(self, content: str) -> List[str]:
        """
        提取产品分类
        
        Args:
            content: 网页内容
            
        Returns:
            List[str]: 分类列表
        """
        categories = []
        
        # 查找分类相关信息
        category_patterns = [
            r'分类[：:]\s*([^\n]+)',
            r'类别[：:]\s*([^\n]+)',
            r'Category[：:]\s*([^\n]+)',
            r'Categories[：:]\s*([^\n]+)',
        ]
        
        for pattern in category_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                cat_text = match.group(1).strip()
                # 分割多个分类
                cats = re.split(r'[,，/\|]', cat_text)
                for cat in cats:
                    cat = cat.strip()
                    if cat:
                        categories.append(cat)
        
        return categories
    
    def _extract_tags(self, content: str) -> List[str]:
        """
        提取产品标签
        
        Args:
            content: 网页内容
            
        Returns:
            List[str]: 标签列表
        """
        tags = []
        
        # 查找标签相关信息
        tag_patterns = [
            r'标签[：:]\s*([^\n]+)',
            r'Tags[：:]\s*([^\n]+)',
            r'关键词[：:]\s*([^\n]+)',
            r'Keywords[：:]\s*([^\n]+)',
        ]
        
        for pattern in tag_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                tag_text = match.group(1).strip()
                # 分割多个标签
                tag_list = re.split(r'[,，\s]+', tag_text)
                for tag in tag_list:
                    tag = tag.strip().lstrip('#')
                    if tag:
                        tags.append(tag)
        
        return tags
    
    def _extract_brand_model(self, content: str) -> Dict[str, str]:
        """
        提取品牌和型号信息
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 包含品牌和型号信息
        """
        brand_model = {'brand': '', 'model': ''}
        
        # 品牌模式
        brand_patterns = [
            r'品牌[：:]\s*([^\n]+)',
            r'Brand[：:]\s*([^\n]+)',
            r'制造商[：:]\s*([^\n]+)',
            r'Manufacturer[：:]\s*([^\n]+)',
        ]
        
        for pattern in brand_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                brand_model['brand'] = match.group(1).strip()
                break
        
        # 型号模式
        model_patterns = [
            r'型号[：:]\s*([^\n]+)',
            r'Model[：:]\s*([^\n]+)',
            r'产品型号[：:]\s*([^\n]+)',
            r'Product Model[：:]\s*([^\n]+)',
        ]
        
        for pattern in model_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                brand_model['model'] = match.group(1).strip()
                break
        
        return brand_model
    
    def _extract_availability(self, content: str) -> str:
        """
        提取库存状态
        
        Args:
            content: 网页内容
            
        Returns:
            str: 库存状态
        """
        availability_patterns = [
            r'库存[：:]\s*([^\n]+)',
            r'现货[：:]\s*([^\n]+)',
            r'Stock[：:]\s*([^\n]+)',
            r'Availability[：:]\s*([^\n]+)',
            r'(有货|现货|缺货|预订|停产)',
            r'(In Stock|Out of Stock|Available|Unavailable)',
        ]
        
        for pattern in availability_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def _extract_review_info(self, content: str) -> Dict:
        """
        提取评价信息
        
        Args:
            content: 网页内容
            
        Returns:
            Dict: 评价信息
        """
        review_info = {'rating': 0.0, 'count': 0, 'reviews': []}
        
        # 评分模式
        rating_patterns = [
            r'评分[：:]\s*([\d.]+)',
            r'Rating[：:]\s*([\d.]+)',
            r'([\d.]+)\s*星',
            r'([\d.]+)\s*分',
            r'([\d.]+)/5',
        ]
        
        for pattern in rating_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    rating = float(match.group(1))
                    if 0 <= rating <= 5:
                        review_info['rating'] = rating
                        break
                except ValueError:
                    continue
        
        # 评价数量模式
        count_patterns = [
            r'(\d+)\s*条评价',
            r'(\d+)\s*个评价',
            r'(\d+)\s*reviews?',
            r'评价数[：:]\s*(\d+)',
        ]
        
        for pattern in count_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    count = int(match.group(1))
                    review_info['count'] = count
                    break
                except ValueError:
                    continue
        
        return review_info
    
    def _find_section_by_keywords(self, content: str, keywords: List[str]) -> str:
        """
        根据关键词查找内容中的特定部分
        
        Args:
            content: 网页内容
            keywords: 关键词列表
            
        Returns:
            str: 找到的部分内容
        """
        lines = content.split('\n')
        section_start = -1
        section_level = 0
        
        # 查找包含关键词的标题
        for i, line in enumerate(lines):
            if line.strip().startswith('#'):
                title_text = line.strip().lstrip('#').strip()
                if any(keyword.lower() in title_text.lower() for keyword in keywords):
                    section_start = i
                    section_level = len(line.strip()) - len(line.strip().lstrip('#'))
                    break
        
        if section_start == -1:
            return ""
        
        # 提取该部分的内容
        section_lines = []
        for i in range(section_start + 1, len(lines)):
            line = lines[i]
            if line.strip().startswith('#'):
                # 遇到同级或更高级标题时停止
                current_level = len(line.strip()) - len(line.strip().lstrip('#'))
                if current_level <= section_level:
                    break
            section_lines.append(line)
        
        return '\n'.join(section_lines)
    
    def to_dict(self, product: ProductInfo) -> Dict:
        """
        将产品信息转换为字典格式
        
        Args:
            product: 产品信息对象
            
        Returns:
            Dict: 产品信息字典
        """
        return asdict(product)
    
    def to_json(self, product: ProductInfo, indent: int = 2) -> str:
        """
        将产品信息转换为JSON格式
        
        Args:
            product: 产品信息对象
            indent: JSON缩进
            
        Returns:
            str: JSON格式的产品信息
        """
        return json.dumps(self.to_dict(product), ensure_ascii=False, indent=indent)

# 使用示例
if __name__ == "__main__":
    # 创建分析器实例
    analyzer = ProductAnalyzer()
    
    # 示例内容
    sample_content = """
# iPhone 15 Pro Max

**价格：** ¥9,999
**原价：** ¥10,999

## 产品描述
iPhone 15 Pro Max 采用钛金属设计，配备强大的A17 Pro芯片，提供卓越的性能和续航能力。

## 技术规格
- **屏幕尺寸：** 6.7英寸
- **处理器：** A17 Pro芯片
- **存储容量：** 256GB
- **摄像头：** 48MP主摄像头
- **电池续航：** 最长29小时视频播放

## 产品特性
- 钛金属设计，轻盈坚固
- A17 Pro芯片，性能强劲
- 48MP主摄像头系统
- 动作按钮，快速操作
- USB-C接口

**品牌：** Apple
**型号：** iPhone 15 Pro Max
**库存：** 有货
**评分：** 4.8分
**评价数：** 1,234条评价
"""
    
    # 提取产品信息
    product_info = analyzer.extract_product_info(sample_content)
    
    # 输出结果
    print("提取的产品信息：")
    print(analyzer.to_json(product_info))