#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技术架构分析模块
功能：分析竞品网站的技术栈、框架、服务器配置等技术信息
作者：AI助手
"""

import re
import json
import asyncio
import aiohttp
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass, asdict
from urllib.parse import urljoin, urlparse
from pathlib import Path
from loguru import logger
import hashlib
import base64

@dataclass
class TechStackInfo:
    """
    技术栈信息类
    """
    # 前端技术
    frontend_frameworks: List[str] = None
    javascript_libraries: List[str] = None
    css_frameworks: List[str] = None
    ui_components: List[str] = None
    
    # 后端技术
    backend_frameworks: List[str] = None
    programming_languages: List[str] = None
    web_servers: List[str] = None
    databases: List[str] = None
    
    # 云服务和CDN
    cloud_providers: List[str] = None
    cdn_services: List[str] = None
    hosting_providers: List[str] = None
    
    # 分析工具
    analytics_tools: List[str] = None
    marketing_tools: List[str] = None
    monitoring_tools: List[str] = None
    
    # 安全技术
    security_tools: List[str] = None
    ssl_info: Dict[str, Any] = None
    
    # 性能优化
    performance_tools: List[str] = None
    caching_technologies: List[str] = None
    
    def __post_init__(self):
        # 初始化所有列表字段
        for field_name, field_type in self.__annotations__.items():
            if getattr(self, field_name) is None:
                if field_type == List[str]:
                    setattr(self, field_name, [])
                elif field_type == Dict[str, Any]:
                    setattr(self, field_name, {})

@dataclass
class ServerInfo:
    """
    服务器信息类
    """
    server_software: str = ""
    response_headers: Dict[str, str] = None
    status_codes: Dict[str, int] = None
    response_times: Dict[str, float] = None
    ssl_certificate: Dict[str, Any] = None
    security_headers: Dict[str, str] = None
    
    def __post_init__(self):
        if self.response_headers is None:
            self.response_headers = {}
        if self.status_codes is None:
            self.status_codes = {}
        if self.response_times is None:
            self.response_times = {}
        if self.ssl_certificate is None:
            self.ssl_certificate = {}
        if self.security_headers is None:
            self.security_headers = {}

@dataclass
class PerformanceMetrics:
    """
    性能指标类
    """
    page_load_time: float = 0.0
    first_contentful_paint: float = 0.0
    largest_contentful_paint: float = 0.0
    cumulative_layout_shift: float = 0.0
    first_input_delay: float = 0.0
    
    # 资源大小
    total_page_size: int = 0
    html_size: int = 0
    css_size: int = 0
    js_size: int = 0
    image_size: int = 0
    
    # 资源数量
    total_requests: int = 0
    css_requests: int = 0
    js_requests: int = 0
    image_requests: int = 0
    font_requests: int = 0
    
    # 缓存信息
    cached_resources: int = 0
    cache_hit_ratio: float = 0.0

class TechnologyDetector:
    """
    技术检测器
    """
    
    def __init__(self):
        """
        初始化技术检测器
        """
        self.logger = logger
        self.tech_signatures = self._load_tech_signatures()
    
    def _load_tech_signatures(self) -> Dict[str, Dict]:
        """
        加载技术特征库
        
        Returns:
            Dict[str, Dict]: 技术特征字典
        """
        return {
            'frontend_frameworks': {
                'React': {
                    'patterns': [r'react', r'_react', r'React\.createElement'],
                    'headers': [],
                    'meta': ['generator'],
                    'scripts': [r'react\..*\.js', r'react-dom']
                },
                'Vue.js': {
                    'patterns': [r'Vue', r'vue\.js', r'__vue__'],
                    'headers': [],
                    'meta': [],
                    'scripts': [r'vue\..*\.js']
                },
                'Angular': {
                    'patterns': [r'ng-', r'angular', r'Angular'],
                    'headers': [],
                    'meta': [],
                    'scripts': [r'angular\..*\.js']
                },
                'jQuery': {
                    'patterns': [r'jQuery', r'\$\('],
                    'headers': [],
                    'meta': [],
                    'scripts': [r'jquery.*\.js']
                },
                'Bootstrap': {
                    'patterns': [r'bootstrap', r'btn-', r'col-'],
                    'headers': [],
                    'meta': [],
                    'scripts': [r'bootstrap.*\.js'],
                    'css': [r'bootstrap.*\.css']
                }
            },
            'backend_frameworks': {
                'Django': {
                    'headers': ['X-Django-Version'],
                    'patterns': [r'django', r'csrftoken'],
                    'cookies': ['csrftoken', 'sessionid']
                },
                'Flask': {
                    'headers': ['Server'],
                    'patterns': [r'flask'],
                    'cookies': ['session']
                },
                'Express.js': {
                    'headers': ['X-Powered-By'],
                    'patterns': [r'express'],
                    'cookies': []
                },
                'Spring Boot': {
                    'headers': ['X-Application-Context'],
                    'patterns': [r'spring', r'jsessionid'],
                    'cookies': ['JSESSIONID']
                },
                'Laravel': {
                    'headers': [],
                    'patterns': [r'laravel', r'_token'],
                    'cookies': ['laravel_session']
                },
                'Ruby on Rails': {
                    'headers': [],
                    'patterns': [r'rails', r'authenticity_token'],
                    'cookies': ['_session_id']
                }
            },
            'web_servers': {
                'Nginx': {
                    'headers': ['Server'],
                    'patterns': [r'nginx']
                },
                'Apache': {
                    'headers': ['Server'],
                    'patterns': [r'apache']
                },
                'IIS': {
                    'headers': ['Server'],
                    'patterns': [r'iis', r'microsoft']
                },
                'Cloudflare': {
                    'headers': ['CF-Ray', 'CF-Cache-Status'],
                    'patterns': []
                }
            },
            'analytics_tools': {
                'Google Analytics': {
                    'patterns': [r'google-analytics', r'gtag', r'ga\('],
                    'scripts': [r'googletagmanager', r'google-analytics']
                },
                'Baidu Analytics': {
                    'patterns': [r'baidu.*analytics', r'hm\.js'],
                    'scripts': [r'hm\.baidu\.com']
                },
                'Adobe Analytics': {
                    'patterns': [r'adobe.*analytics', r'omniture'],
                    'scripts': [r'omtrdc\.net']
                },
                'Hotjar': {
                    'patterns': [r'hotjar'],
                    'scripts': [r'hotjar\.com']
                }
            },
            'cdn_services': {
                'Cloudflare': {
                    'headers': ['CF-Ray'],
                    'patterns': [r'cloudflare']
                },
                'AWS CloudFront': {
                    'headers': ['X-Amz-Cf-Id'],
                    'patterns': [r'cloudfront']
                },
                'MaxCDN': {
                    'headers': ['X-Cache'],
                    'patterns': [r'maxcdn']
                },
                'jsDelivr': {
                    'patterns': [r'jsdelivr'],
                    'scripts': [r'cdn\.jsdelivr\.net']
                },
                'cdnjs': {
                    'patterns': [r'cdnjs'],
                    'scripts': [r'cdnjs\.cloudflare\.com']
                }
            },
            'cms_platforms': {
                'WordPress': {
                    'patterns': [r'wp-content', r'wp-includes', r'wordpress'],
                    'meta': ['generator'],
                    'scripts': [r'wp-.*\.js']
                },
                'Drupal': {
                    'patterns': [r'drupal', r'sites/default'],
                    'meta': ['generator'],
                    'headers': ['X-Drupal-Cache']
                },
                'Joomla': {
                    'patterns': [r'joomla', r'option=com_'],
                    'meta': ['generator']
                },
                'Shopify': {
                    'patterns': [r'shopify', r'shop\.js'],
                    'headers': ['X-Shopify-Stage']
                }
            }
        }
    
    def detect_from_html(self, html_content: str, url: str) -> TechStackInfo:
        """
        从HTML内容检测技术栈
        
        Args:
            html_content: HTML内容
            url: 页面URL
            
        Returns:
            TechStackInfo: 检测到的技术栈信息
        """
        tech_info = TechStackInfo()
        
        # 检测各类技术
        for category, technologies in self.tech_signatures.items():
            detected_techs = []
            
            for tech_name, signatures in technologies.items():
                if self._match_technology(html_content, signatures):
                    detected_techs.append(tech_name)
            
            # 根据类别设置对应字段
            if category == 'frontend_frameworks':
                tech_info.frontend_frameworks.extend(detected_techs)
            elif category == 'backend_frameworks':
                tech_info.backend_frameworks.extend(detected_techs)
            elif category == 'web_servers':
                tech_info.web_servers.extend(detected_techs)
            elif category == 'analytics_tools':
                tech_info.analytics_tools.extend(detected_techs)
            elif category == 'cdn_services':
                tech_info.cdn_services.extend(detected_techs)
            elif category == 'cms_platforms':
                # CMS平台可以归类到后端框架
                tech_info.backend_frameworks.extend(detected_techs)
        
        # 检测JavaScript库
        tech_info.javascript_libraries = self._detect_js_libraries(html_content)
        
        # 检测CSS框架
        tech_info.css_frameworks = self._detect_css_frameworks(html_content)
        
        return tech_info
    
    def _match_technology(self, content: str, signatures: Dict) -> bool:
        """
        匹配技术特征
        
        Args:
            content: 内容
            signatures: 技术特征
            
        Returns:
            bool: 是否匹配
        """
        # 检查模式匹配
        for pattern in signatures.get('patterns', []):
            if re.search(pattern, content, re.IGNORECASE):
                return True
        
        # 检查脚本标签
        for script_pattern in signatures.get('scripts', []):
            script_regex = rf'<script[^>]*src=["\'][^"\'].*{script_pattern}.*["\'][^>]*>'
            if re.search(script_regex, content, re.IGNORECASE):
                return True
        
        # 检查CSS链接
        for css_pattern in signatures.get('css', []):
            css_regex = rf'<link[^>]*href=["\'][^"\'].*{css_pattern}.*["\'][^>]*>'
            if re.search(css_regex, content, re.IGNORECASE):
                return True
        
        # 检查meta标签
        for meta_attr in signatures.get('meta', []):
            meta_regex = rf'<meta[^>]*{meta_attr}[^>]*>'
            if re.search(meta_regex, content, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_js_libraries(self, html_content: str) -> List[str]:
        """
        检测JavaScript库
        
        Args:
            html_content: HTML内容
            
        Returns:
            List[str]: 检测到的JavaScript库列表
        """
        libraries = []
        
        # 常见JavaScript库的特征
        js_patterns = {
            'Lodash': r'lodash',
            'Moment.js': r'moment\.js',
            'Chart.js': r'chart\.js',
            'D3.js': r'd3\.js',
            'Three.js': r'three\.js',
            'Axios': r'axios',
            'Socket.io': r'socket\.io',
            'Swiper': r'swiper',
            'AOS': r'aos\.js',
            'GSAP': r'gsap'
        }
        
        for lib_name, pattern in js_patterns.items():
            if re.search(pattern, html_content, re.IGNORECASE):
                libraries.append(lib_name)
        
        return libraries
    
    def _detect_css_frameworks(self, html_content: str) -> List[str]:
        """
        检测CSS框架
        
        Args:
            html_content: HTML内容
            
        Returns:
            List[str]: 检测到的CSS框架列表
        """
        frameworks = []
        
        # 常见CSS框架的特征
        css_patterns = {
            'Tailwind CSS': r'tailwind',
            'Bulma': r'bulma',
            'Foundation': r'foundation',
            'Semantic UI': r'semantic.*ui',
            'Materialize': r'materialize',
            'Ant Design': r'antd',
            'Element UI': r'element-ui'
        }
        
        for framework_name, pattern in css_patterns.items():
            if re.search(pattern, html_content, re.IGNORECASE):
                frameworks.append(framework_name)
        
        return frameworks
    
    def detect_from_headers(self, headers: Dict[str, str]) -> TechStackInfo:
        """
        从HTTP头部检测技术栈
        
        Args:
            headers: HTTP响应头
            
        Returns:
            TechStackInfo: 检测到的技术栈信息
        """
        tech_info = TechStackInfo()
        
        # 检查服务器信息
        server_header = headers.get('Server', '').lower()
        if 'nginx' in server_header:
            tech_info.web_servers.append('Nginx')
        if 'apache' in server_header:
            tech_info.web_servers.append('Apache')
        if 'iis' in server_header:
            tech_info.web_servers.append('IIS')
        
        # 检查技术栈标识
        powered_by = headers.get('X-Powered-By', '').lower()
        if 'php' in powered_by:
            tech_info.programming_languages.append('PHP')
        if 'asp.net' in powered_by:
            tech_info.programming_languages.append('ASP.NET')
        if 'express' in powered_by:
            tech_info.backend_frameworks.append('Express.js')
        
        # 检查CDN
        if 'CF-Ray' in headers:
            tech_info.cdn_services.append('Cloudflare')
        if 'X-Amz-Cf-Id' in headers:
            tech_info.cdn_services.append('AWS CloudFront')
        
        return tech_info

class PerformanceAnalyzer:
    """
    性能分析器
    """
    
    def __init__(self):
        """
        初始化性能分析器
        """
        self.logger = logger
    
    async def analyze_performance(self, url: str, session: aiohttp.ClientSession) -> PerformanceMetrics:
        """
        分析网站性能
        
        Args:
            url: 目标URL
            session: HTTP会话
            
        Returns:
            PerformanceMetrics: 性能指标
        """
        metrics = PerformanceMetrics()
        
        try:
            # 测量页面加载时间
            import time
            start_time = time.time()
            
            async with session.get(url) as response:
                content = await response.read()
                load_time = time.time() - start_time
                
                metrics.page_load_time = load_time
                metrics.html_size = len(content)
                
                # 分析HTML内容获取资源信息
                html_content = content.decode('utf-8', errors='ignore')
                await self._analyze_resources(html_content, url, session, metrics)
                
        except Exception as e:
            self.logger.error(f"性能分析失败: {e}")
        
        return metrics
    
    async def _analyze_resources(self, html_content: str, base_url: str, 
                               session: aiohttp.ClientSession, metrics: PerformanceMetrics):
        """
        分析页面资源
        
        Args:
            html_content: HTML内容
            base_url: 基础URL
            session: HTTP会话
            metrics: 性能指标对象
        """
        # 提取CSS链接
        css_links = re.findall(r'<link[^>]*href=["\'](([^"\']*\.css)[^"\']*)["\'][^>]*>', html_content)
        metrics.css_requests = len(css_links)
        
        # 提取JavaScript链接
        js_links = re.findall(r'<script[^>]*src=["\'](([^"\']*\.js)[^"\']*)["\'][^>]*>', html_content)
        metrics.js_requests = len(js_links)
        
        # 提取图片链接
        img_links = re.findall(r'<img[^>]*src=["\'](([^"\']*\.jpg|png|gif|webp|svg)[^"\']*)["\'][^>]*>', html_content)
        metrics.image_requests = len(img_links)
        
        # 提取字体链接
        font_links = re.findall(r'<link[^>]*href=["\'](([^"\']*\.(?:woff|woff2|ttf|eot))[^"\']*)["\'][^>]*>', html_content)
        metrics.font_requests = len(font_links)
        
        metrics.total_requests = metrics.css_requests + metrics.js_requests + metrics.image_requests + metrics.font_requests
        
        # 采样分析资源大小（避免请求过多资源）
        # 由于正则表达式返回元组，需要提取第一个元素作为URL
        css_urls = [link[0] for link in css_links][:3]
        js_urls = [link[0] for link in js_links][:3]
        img_urls = img_links[:5]  # img_links现在直接返回字符串列表
        font_urls = [link[0] for link in font_links][:2]
        sample_resources = (css_urls + js_urls + img_urls + font_urls)[:10]
        
        for resource_url in sample_resources:
            try:
                full_url = urljoin(base_url, resource_url)
                async with session.head(full_url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    content_length = response.headers.get('Content-Length')
                    if content_length:
                        size = int(content_length)
                        
                        if resource_url.endswith('.css'):
                            metrics.css_size += size
                        elif resource_url.endswith('.js'):
                            metrics.js_size += size
                        elif any(resource_url.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg']):
                            metrics.image_size += size
                            
            except Exception:
                continue
        
        metrics.total_page_size = metrics.html_size + metrics.css_size + metrics.js_size + metrics.image_size

class SecurityAnalyzer:
    """
    安全分析器
    """
    
    def __init__(self):
        """
        初始化安全分析器
        """
        self.logger = logger
    
    def analyze_security_headers(self, headers: Dict[str, str]) -> Dict[str, Any]:
        """
        分析安全头部
        
        Args:
            headers: HTTP响应头
            
        Returns:
            Dict[str, Any]: 安全分析结果
        """
        security_info = {
            'security_headers': {},
            'security_score': 0,
            'recommendations': []
        }
        
        # 重要的安全头部
        important_headers = {
            'Strict-Transport-Security': 'HSTS',
            'Content-Security-Policy': 'CSP',
            'X-Frame-Options': 'Clickjacking Protection',
            'X-Content-Type-Options': 'MIME Type Sniffing Protection',
            'X-XSS-Protection': 'XSS Protection',
            'Referrer-Policy': 'Referrer Policy',
            'Permissions-Policy': 'Permissions Policy'
        }
        
        score = 0
        for header, description in important_headers.items():
            if header in headers:
                security_info['security_headers'][header] = headers[header]
                score += 10
            else:
                security_info['recommendations'].append(f"建议添加 {header} 头部以增强安全性")
        
        # 检查HTTPS
        if headers.get('Strict-Transport-Security'):
            score += 20
        else:
            security_info['recommendations'].append("建议启用HSTS以强制HTTPS连接")
        
        security_info['security_score'] = min(score, 100)
        
        return security_info
    
    def analyze_ssl_certificate(self, url: str) -> Dict[str, Any]:
        """
        分析SSL证书信息
        
        Args:
            url: 目标URL
            
        Returns:
            Dict[str, Any]: SSL证书信息
        """
        ssl_info = {
            'has_ssl': False,
            'certificate_info': {},
            'security_level': 'Unknown'
        }
        
        try:
            import ssl
            import socket
            from urllib.parse import urlparse
            
            parsed_url = urlparse(url)
            if parsed_url.scheme == 'https':
                ssl_info['has_ssl'] = True
                
                # 获取证书信息
                context = ssl.create_default_context()
                with socket.create_connection((parsed_url.hostname, 443), timeout=10) as sock:
                    with context.wrap_socket(sock, server_hostname=parsed_url.hostname) as ssock:
                        cert = ssock.getpeercert()
                        
                        ssl_info['certificate_info'] = {
                            'subject': dict(x[0] for x in cert.get('subject', [])),
                            'issuer': dict(x[0] for x in cert.get('issuer', [])),
                            'version': cert.get('version'),
                            'serial_number': cert.get('serialNumber'),
                            'not_before': cert.get('notBefore'),
                            'not_after': cert.get('notAfter')
                        }
                        
                        # 评估安全级别
                        cipher = ssock.cipher()
                        if cipher:
                            ssl_info['cipher_suite'] = cipher[0]
                            ssl_info['ssl_version'] = cipher[1]
                            
                            # 简单的安全级别评估
                            if 'TLS' in cipher[1] and '1.2' in cipher[1] or '1.3' in cipher[1]:
                                ssl_info['security_level'] = 'Good'
                            elif 'TLS' in cipher[1]:
                                ssl_info['security_level'] = 'Fair'
                            else:
                                ssl_info['security_level'] = 'Poor'
                        
        except Exception as e:
            self.logger.warning(f"SSL分析失败: {e}")
        
        return ssl_info

class TechAnalyzer:
    """
    技术架构分析器主类
    """
    
    def __init__(self):
        """
        初始化技术架构分析器
        """
        self.tech_detector = TechnologyDetector()
        self.performance_analyzer = PerformanceAnalyzer()
        self.security_analyzer = SecurityAnalyzer()
        self.logger = logger
    
    async def analyze_website(self, url: str, timeout: int = 30) -> Dict[str, Any]:
        """
        分析网站技术架构
        
        Args:
            url: 目标URL
            timeout: 超时时间（秒）
            
        Returns:
            Dict[str, Any]: 技术分析结果
        """
        analysis_result = {
            'url': url,
            'timestamp': asyncio.get_event_loop().time(),
            'tech_stack': {},
            'server_info': {},
            'performance_metrics': {},
            'security_analysis': {},
            'recommendations': []
        }
        
        try:
            timeout_config = aiohttp.ClientTimeout(total=timeout)
            async with aiohttp.ClientSession(timeout=timeout_config) as session:
                # 获取页面内容和响应头
                async with session.get(url) as response:
                    html_content = await response.text()
                    headers = dict(response.headers)
                    status_code = response.status
                    
                    # 技术栈检测
                    tech_from_html = self.tech_detector.detect_from_html(html_content, url)
                    tech_from_headers = self.tech_detector.detect_from_headers(headers)
                    
                    # 合并技术栈信息
                    combined_tech = self._merge_tech_stacks(tech_from_html, tech_from_headers)
                    analysis_result['tech_stack'] = asdict(combined_tech)
                    
                    # 服务器信息
                    server_info = ServerInfo(
                        server_software=headers.get('Server', ''),
                        response_headers=headers,
                        status_codes={url: status_code}
                    )
                    analysis_result['server_info'] = asdict(server_info)
                    
                    # 性能分析
                    performance_metrics = await self.performance_analyzer.analyze_performance(url, session)
                    analysis_result['performance_metrics'] = asdict(performance_metrics)
                    
                    # 安全分析
                    security_headers = self.security_analyzer.analyze_security_headers(headers)
                    ssl_info = self.security_analyzer.analyze_ssl_certificate(url)
                    
                    analysis_result['security_analysis'] = {
                        'security_headers': security_headers,
                        'ssl_certificate': ssl_info
                    }
                    
                    # 生成建议
                    recommendations = self._generate_recommendations(analysis_result)
                    analysis_result['recommendations'] = recommendations
                    
        except Exception as e:
            self.logger.error(f"技术分析失败 {url}: {e}")
            analysis_result['error'] = str(e)
        
        return analysis_result
    
    def _merge_tech_stacks(self, tech1: TechStackInfo, tech2: TechStackInfo) -> TechStackInfo:
        """
        合并两个技术栈信息
        
        Args:
            tech1: 技术栈信息1
            tech2: 技术栈信息2
            
        Returns:
            TechStackInfo: 合并后的技术栈信息
        """
        merged = TechStackInfo()
        
        # 合并所有列表字段
        for field_name in merged.__annotations__:
            if hasattr(tech1, field_name) and hasattr(tech2, field_name):
                list1 = getattr(tech1, field_name) or []
                list2 = getattr(tech2, field_name) or []
                
                if isinstance(list1, list) and isinstance(list2, list):
                    # 去重合并
                    combined = list(set(list1 + list2))
                    setattr(merged, field_name, combined)
                elif isinstance(list1, dict) and isinstance(list2, dict):
                    # 字典合并
                    combined = {**list1, **list2}
                    setattr(merged, field_name, combined)
        
        return merged
    
    def _generate_recommendations(self, analysis_result: Dict[str, Any]) -> List[str]:
        """
        生成优化建议
        
        Args:
            analysis_result: 分析结果
            
        Returns:
            List[str]: 建议列表
        """
        recommendations = []
        
        # 性能建议
        performance = analysis_result.get('performance_metrics', {})
        if performance.get('page_load_time', 0) > 3:
            recommendations.append("页面加载时间较长，建议优化资源加载")
        
        if performance.get('total_requests', 0) > 50:
            recommendations.append("HTTP请求数量较多，建议合并资源文件")
        
        if performance.get('total_page_size', 0) > 2 * 1024 * 1024:  # 2MB
            recommendations.append("页面总大小较大，建议压缩资源")
        
        # 安全建议
        security = analysis_result.get('security_analysis', {})
        security_headers = security.get('security_headers', {})
        
        if security_headers.get('security_score', 0) < 70:
            recommendations.append("安全头部配置不完整，建议添加更多安全头部")
        
        ssl_info = security.get('ssl_certificate', {})
        if not ssl_info.get('has_ssl', False):
            recommendations.append("建议启用HTTPS以提高安全性")
        elif ssl_info.get('security_level') == 'Poor':
            recommendations.append("SSL/TLS配置较弱，建议升级到更安全的版本")
        
        # 技术栈建议
        tech_stack = analysis_result.get('tech_stack', {})
        
        # 检查是否使用了现代前端框架
        frontend_frameworks = tech_stack.get('frontend_frameworks', [])
        if not frontend_frameworks:
            recommendations.append("考虑使用现代前端框架以提高开发效率")
        
        # 检查是否使用了CDN
        cdn_services = tech_stack.get('cdn_services', [])
        if not cdn_services:
            recommendations.append("建议使用CDN服务以提高全球访问速度")
        
        return recommendations
    
    def generate_tech_report(self, analysis_result: Dict[str, Any]) -> str:
        """
        生成技术分析报告
        
        Args:
            analysis_result: 分析结果
            
        Returns:
            str: Markdown格式的报告
        """
        url = analysis_result.get('url', '')
        tech_stack = analysis_result.get('tech_stack', {})
        server_info = analysis_result.get('server_info', {})
        performance = analysis_result.get('performance_metrics', {})
        security = analysis_result.get('security_analysis', {})
        recommendations = analysis_result.get('recommendations', [])
        
        report = f"""
# 技术架构分析报告

**分析目标:** {url}  
**分析时间:** {analysis_result.get('timestamp', '')}  

## 技术栈概览

### 前端技术
- **框架:** {', '.join(tech_stack.get('frontend_frameworks', []) or ['未检测到'])}
- **JavaScript库:** {', '.join(tech_stack.get('javascript_libraries', []) or ['未检测到'])}
- **CSS框架:** {', '.join(tech_stack.get('css_frameworks', []) or ['未检测到'])}

### 后端技术
- **框架:** {', '.join(tech_stack.get('backend_frameworks', []) or ['未检测到'])}
- **编程语言:** {', '.join(tech_stack.get('programming_languages', []) or ['未检测到'])}
- **Web服务器:** {', '.join(tech_stack.get('web_servers', []) or ['未检测到'])}

### 基础设施
- **CDN服务:** {', '.join(tech_stack.get('cdn_services', []) or ['未检测到'])}
- **云服务商:** {', '.join(tech_stack.get('cloud_providers', []) or ['未检测到'])}

### 分析工具
- **统计分析:** {', '.join(tech_stack.get('analytics_tools', []) or ['未检测到'])}
- **营销工具:** {', '.join(tech_stack.get('marketing_tools', []) or ['未检测到'])}

## 服务器信息

- **服务器软件:** {server_info.get('server_software', '未知')}
- **响应状态:** {list(server_info.get('status_codes', {}).values())[0] if server_info.get('status_codes') else '未知'}

## 性能指标

- **页面加载时间:** {performance.get('page_load_time', 0):.2f} 秒
- **页面总大小:** {performance.get('total_page_size', 0) / 1024:.1f} KB
- **HTTP请求数:** {performance.get('total_requests', 0)}
- **CSS文件数:** {performance.get('css_requests', 0)}
- **JavaScript文件数:** {performance.get('js_requests', 0)}
- **图片文件数:** {performance.get('image_requests', 0)}

## 安全分析

### SSL/TLS
- **HTTPS启用:** {'是' if security.get('ssl_certificate', {}).get('has_ssl') else '否'}
- **安全级别:** {security.get('ssl_certificate', {}).get('security_level', '未知')}

### 安全头部
- **安全得分:** {security.get('security_headers', {}).get('security_score', 0)}/100

## 优化建议

"""
        
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                report += f"{i}. {rec}\n"
        else:
            report += "暂无特别建议，网站技术配置良好。\n"
        
        report += "\n---\n*此报告由竞品技术分析工具自动生成*"
        
        return report
    
    def save_analysis_result(self, analysis_result: Dict[str, Any], output_dir: str = "tech_analysis"):
        """
        保存分析结果
        
        Args:
            analysis_result: 分析结果
            output_dir: 输出目录
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # 生成文件名
        url = analysis_result.get('url', '')
        domain = urlparse(url).netloc.replace('.', '_')
        timestamp = int(analysis_result.get('timestamp', 0))
        
        # 保存JSON结果
        json_file = output_path / f"{domain}_{timestamp}_tech_analysis.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2, default=str)
        
        # 保存Markdown报告
        report = self.generate_tech_report(analysis_result)
        md_file = output_path / f"{domain}_{timestamp}_tech_report.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        self.logger.info(f"技术分析结果已保存: {json_file}, {md_file}")

async def main():
    """
    主函数 - 演示技术分析功能
    """
    analyzer = TechAnalyzer()
    
    # 示例URL列表
    test_urls = [
        "https://www.apple.com",
        "https://www.xiaomi.com",
        "https://www.huawei.com"
    ]
    
    for url in test_urls:
        print(f"\n🔍 分析网站: {url}")
        print("=" * 50)
        
        try:
            result = await analyzer.analyze_website(url)
            
            # 打印简要结果
            tech_stack = result.get('tech_stack', {})
            print(f"前端框架: {', '.join(tech_stack.get('frontend_frameworks', []) or ['未检测到'])}")
            print(f"后端技术: {', '.join(tech_stack.get('backend_frameworks', []) or ['未检测到'])}")
            print(f"Web服务器: {', '.join(tech_stack.get('web_servers', []) or ['未检测到'])}")
            print(f"CDN服务: {', '.join(tech_stack.get('cdn_services', []) or ['未检测到'])}")
            
            performance = result.get('performance_metrics', {})
            print(f"加载时间: {performance.get('page_load_time', 0):.2f} 秒")
            
            security = result.get('security_analysis', {})
            ssl_info = security.get('ssl_certificate', {})
            print(f"HTTPS: {'是' if ssl_info.get('has_ssl') else '否'}")
            
            # 保存结果
            analyzer.save_analysis_result(result)
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")
        
        # 添加延迟避免过于频繁的请求
        await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())