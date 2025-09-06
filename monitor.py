#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
竞品监控和预警模块
功能：定时监控竞品网站变化，发送预警通知
作者：AI助手
"""

import asyncio
import json
import smtplib
import time
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import hashlib
import difflib
from loguru import logger

# 导入自定义模块
from enhanced_crawler import EnhancedCompetitorCrawler
from config import ConfigManager
from product_analyzer import ProductAnalyzer
from seo_analyzer import SEOAnalyzer

@dataclass
class MonitorConfig:
    """
    监控配置类
    """
    # 监控间隔（小时）
    monitor_interval_hours: int = 24
    
    # 启用的监控功能
    enable_price_monitoring: bool = True
    enable_content_monitoring: bool = True
    enable_seo_monitoring: bool = True
    enable_product_monitoring: bool = True
    
    # 变化阈值
    price_change_threshold: float = 0.05  # 5%价格变化
    content_change_threshold: float = 0.1  # 10%内容变化
    seo_score_change_threshold: float = 5.0  # SEO得分变化5分
    
    # 邮件通知配置
    enable_email_alerts: bool = False
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    email_username: str = ""
    email_password: str = ""
    alert_recipients: List[str] = None
    
    # 微信通知配置（企业微信机器人）
    enable_wechat_alerts: bool = False
    wechat_webhook_url: str = ""
    
    # 钉钉通知配置
    enable_dingtalk_alerts: bool = False
    dingtalk_webhook_url: str = ""
    dingtalk_secret: str = ""
    
    def __post_init__(self):
        if self.alert_recipients is None:
            self.alert_recipients = []

@dataclass
class MonitorRecord:
    """
    监控记录类
    """
    timestamp: str
    competitor_name: str
    url: str
    content_hash: str
    product_count: int
    avg_price: float
    seo_score: float
    page_title: str
    meta_description: str
    changes_detected: List[str]
    
class ChangeDetector:
    """
    变化检测器
    """
    
    def __init__(self, config: MonitorConfig):
        """
        初始化变化检测器
        
        Args:
            config: 监控配置
        """
        self.config = config
        self.logger = logger
    
    def calculate_content_hash(self, content: str) -> str:
        """
        计算内容哈希值
        
        Args:
            content: 网页内容
            
        Returns:
            str: 内容哈希值
        """
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def detect_price_changes(self, old_products: List[Dict], new_products: List[Dict]) -> List[str]:
        """
        检测价格变化
        
        Args:
            old_products: 旧产品数据
            new_products: 新产品数据
            
        Returns:
            List[str]: 价格变化描述列表
        """
        changes = []
        
        # 创建产品映射（基于产品名称）
        old_price_map = {p.get('name', ''): p.get('price', 0) for p in old_products if p.get('price', 0) > 0}
        new_price_map = {p.get('name', ''): p.get('price', 0) for p in new_products if p.get('price', 0) > 0}
        
        for product_name in old_price_map:
            if product_name in new_price_map:
                old_price = old_price_map[product_name]
                new_price = new_price_map[product_name]
                
                if old_price > 0:
                    change_rate = abs(new_price - old_price) / old_price
                    if change_rate >= self.config.price_change_threshold:
                        direction = "上涨" if new_price > old_price else "下降"
                        changes.append(
                            f"产品 '{product_name}' 价格{direction}: "
                            f"¥{old_price:.2f} → ¥{new_price:.2f} "
                            f"({change_rate*100:.1f}%)"
                        )
        
        # 检测新增产品
        new_products_set = set(new_price_map.keys()) - set(old_price_map.keys())
        for product_name in new_products_set:
            changes.append(f"新增产品: '{product_name}' (¥{new_price_map[product_name]:.2f})")
        
        # 检测下架产品
        removed_products_set = set(old_price_map.keys()) - set(new_price_map.keys())
        for product_name in removed_products_set:
            changes.append(f"产品下架: '{product_name}'")
        
        return changes
    
    def detect_content_changes(self, old_content: str, new_content: str) -> List[str]:
        """
        检测内容变化
        
        Args:
            old_content: 旧内容
            new_content: 新内容
            
        Returns:
            List[str]: 内容变化描述列表
        """
        changes = []
        
        # 计算内容相似度
        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()
        
        differ = difflib.SequenceMatcher(None, old_lines, new_lines)
        similarity = differ.ratio()
        
        if 1 - similarity >= self.config.content_change_threshold:
            changes.append(f"页面内容发生显著变化 (相似度: {similarity*100:.1f}%)")
            
            # 分析具体变化
            opcodes = differ.get_opcodes()
            added_lines = 0
            deleted_lines = 0
            
            for tag, i1, i2, j1, j2 in opcodes:
                if tag == 'insert':
                    added_lines += j2 - j1
                elif tag == 'delete':
                    deleted_lines += i2 - i1
            
            if added_lines > 0:
                changes.append(f"新增内容: {added_lines} 行")
            if deleted_lines > 0:
                changes.append(f"删除内容: {deleted_lines} 行")
        
        return changes
    
    def detect_seo_changes(self, old_seo: Dict, new_seo: Dict) -> List[str]:
        """
        检测SEO变化
        
        Args:
            old_seo: 旧SEO数据
            new_seo: 新SEO数据
            
        Returns:
            List[str]: SEO变化描述列表
        """
        changes = []
        
        # 检测SEO得分变化
        old_score = old_seo.get('seo_score', 0)
        new_score = new_seo.get('seo_score', 0)
        
        if abs(new_score - old_score) >= self.config.seo_score_change_threshold:
            direction = "提升" if new_score > old_score else "下降"
            changes.append(f"SEO得分{direction}: {old_score:.1f} → {new_score:.1f}")
        
        # 检测标题变化
        old_title = old_seo.get('title_tag', '')
        new_title = new_seo.get('title_tag', '')
        if old_title != new_title:
            changes.append(f"页面标题变化: '{old_title}' → '{new_title}'")
        
        # 检测Meta描述变化
        old_desc = old_seo.get('meta_description', '')
        new_desc = new_seo.get('meta_description', '')
        if old_desc != new_desc:
            changes.append(f"Meta描述变化")
        
        # 检测关键词变化
        old_keywords = set(kw for kw, _ in old_seo.get('top_keywords', [])[:10])
        new_keywords = set(kw for kw, _ in new_seo.get('top_keywords', [])[:10])
        
        added_keywords = new_keywords - old_keywords
        removed_keywords = old_keywords - new_keywords
        
        if added_keywords:
            changes.append(f"新增关键词: {', '.join(list(added_keywords)[:5])}")
        if removed_keywords:
            changes.append(f"移除关键词: {', '.join(list(removed_keywords)[:5])}")
        
        return changes

class NotificationSender:
    """
    通知发送器
    """
    
    def __init__(self, config: MonitorConfig):
        """
        初始化通知发送器
        
        Args:
            config: 监控配置
        """
        self.config = config
        self.logger = logger
    
    async def send_email_alert(self, subject: str, content: str) -> bool:
        """
        发送邮件预警
        
        Args:
            subject: 邮件主题
            content: 邮件内容
            
        Returns:
            bool: 发送是否成功
        """
        if not self.config.enable_email_alerts or not self.config.alert_recipients:
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config.email_username
            msg['To'] = ', '.join(self.config.alert_recipients)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(content, 'html', 'utf-8'))
            
            server = smtplib.SMTP(self.config.smtp_server, self.config.smtp_port)
            server.starttls()
            server.login(self.config.email_username, self.config.email_password)
            
            text = msg.as_string()
            server.sendmail(self.config.email_username, self.config.alert_recipients, text)
            server.quit()
            
            self.logger.info(f"邮件预警发送成功: {subject}")
            return True
            
        except Exception as e:
            self.logger.error(f"邮件发送失败: {e}")
            return False
    
    async def send_wechat_alert(self, content: str) -> bool:
        """
        发送微信预警（企业微信机器人）
        
        Args:
            content: 消息内容
            
        Returns:
            bool: 发送是否成功
        """
        if not self.config.enable_wechat_alerts or not self.config.wechat_webhook_url:
            return False
        
        try:
            import aiohttp
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.config.wechat_webhook_url, json=data) as response:
                    if response.status == 200:
                        self.logger.info("微信预警发送成功")
                        return True
                    else:
                        self.logger.error(f"微信预警发送失败: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"微信预警发送失败: {e}")
            return False
    
    async def send_dingtalk_alert(self, content: str) -> bool:
        """
        发送钉钉预警
        
        Args:
            content: 消息内容
            
        Returns:
            bool: 发送是否成功
        """
        if not self.config.enable_dingtalk_alerts or not self.config.dingtalk_webhook_url:
            return False
        
        try:
            import aiohttp
            import hmac
            import base64
            import urllib.parse
            
            # 计算签名（如果配置了secret）
            timestamp = str(round(time.time() * 1000))
            if self.config.dingtalk_secret:
                secret_enc = self.config.dingtalk_secret.encode('utf-8')
                string_to_sign = f'{timestamp}\n{self.config.dingtalk_secret}'
                string_to_sign_enc = string_to_sign.encode('utf-8')
                hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
                sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
                webhook_url = f"{self.config.dingtalk_webhook_url}&timestamp={timestamp}&sign={sign}"
            else:
                webhook_url = self.config.dingtalk_webhook_url
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=data) as response:
                    if response.status == 200:
                        self.logger.info("钉钉预警发送成功")
                        return True
                    else:
                        self.logger.error(f"钉钉预警发送失败: {response.status}")
                        return False
                        
        except Exception as e:
            self.logger.error(f"钉钉预警发送失败: {e}")
            return False
    
    async def send_alert(self, subject: str, content: str) -> Dict[str, bool]:
        """
        发送所有配置的预警
        
        Args:
            subject: 预警主题
            content: 预警内容
            
        Returns:
            Dict[str, bool]: 各种通知方式的发送结果
        """
        results = {}
        
        # 发送邮件
        if self.config.enable_email_alerts:
            results['email'] = await self.send_email_alert(subject, content)
        
        # 发送微信
        if self.config.enable_wechat_alerts:
            wechat_content = f"【{subject}】\n{content}"
            results['wechat'] = await self.send_wechat_alert(wechat_content)
        
        # 发送钉钉
        if self.config.enable_dingtalk_alerts:
            dingtalk_content = f"【{subject}】\n{content}"
            results['dingtalk'] = await self.send_dingtalk_alert(dingtalk_content)
        
        return results

class CompetitorMonitor:
    """
    竞品监控器
    """
    
    def __init__(self, config_file: str = "monitor_config.json"):
        """
        初始化竞品监控器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.monitor_config = self.load_monitor_config()
        self.config_manager = ConfigManager()
        self.change_detector = ChangeDetector(self.monitor_config)
        self.notification_sender = NotificationSender(self.monitor_config)
        self.history_file = Path("monitor_history.json")
        self.logger = logger
        
        # 设置日志
        logger.add("logs/monitor_{time}.log", rotation="1 day", retention="30 days")
    
    def load_monitor_config(self) -> MonitorConfig:
        """
        加载监控配置
        
        Returns:
            MonitorConfig: 监控配置对象
        """
        config_path = Path(self.config_file)
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                return MonitorConfig(**config_data)
            except Exception as e:
                self.logger.warning(f"加载监控配置失败: {e}，使用默认配置")
        
        # 返回默认配置
        return MonitorConfig()
    
    def save_monitor_config(self):
        """
        保存监控配置
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.monitor_config), f, ensure_ascii=False, indent=2)
            self.logger.info("监控配置保存成功")
        except Exception as e:
            self.logger.error(f"监控配置保存失败: {e}")
    
    def load_history(self) -> Dict[str, MonitorRecord]:
        """
        加载监控历史
        
        Returns:
            Dict[str, MonitorRecord]: 监控历史记录
        """
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                return {
                    url: MonitorRecord(**record) 
                    for url, record in history_data.items()
                }
            except Exception as e:
                self.logger.error(f"加载监控历史失败: {e}")
        
        return {}
    
    def save_history(self, history: Dict[str, MonitorRecord]):
        """
        保存监控历史
        
        Args:
            history: 监控历史记录
        """
        try:
            history_data = {
                url: asdict(record) 
                for url, record in history.items()
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.logger.error(f"保存监控历史失败: {e}")
    
    async def monitor_competitor(self, competitor_info: Dict) -> Optional[MonitorRecord]:
        """
        监控单个竞品
        
        Args:
            competitor_info: 竞品信息
            
        Returns:
            Optional[MonitorRecord]: 监控记录
        """
        url = competitor_info['url']
        name = competitor_info['name']
        
        try:
            self.logger.info(f"开始监控竞品: {name} ({url})")
            
            # 创建爬取器
            crawler = EnhancedCompetitorCrawler(
                max_depth=1,  # 只监控首页
                enable_analysis=True
            )
            
            # 爬取分析
            await crawler.start_crawling(url, name)
            results = crawler.analysis_results
            
            # 提取关键数据
            products = results.get('products', [])
            seo_metrics = results.get('seo_metrics', {})
            
            # 计算平均价格
            prices = [p.get('price', 0) for p in products if p.get('price', 0) > 0]
            avg_price = sum(prices) / len(prices) if prices else 0
            
            # 获取主要SEO数据
            main_seo = seo_metrics.get(url, {}) if isinstance(seo_metrics, dict) else {}
            
            # 创建监控记录
            record = MonitorRecord(
                timestamp=datetime.now().isoformat(),
                competitor_name=name,
                url=url,
                content_hash=self.change_detector.calculate_content_hash(str(results)),
                product_count=len(products),
                avg_price=avg_price,
                seo_score=main_seo.get('seo_score', 0),
                page_title=main_seo.get('title_tag', ''),
                meta_description=main_seo.get('meta_description', ''),
                changes_detected=[]
            )
            
            self.logger.info(f"竞品监控完成: {name}")
            return record
            
        except Exception as e:
            self.logger.error(f"监控竞品失败 {name}: {e}")
            return None
    
    async def detect_changes(self, old_record: MonitorRecord, new_record: MonitorRecord) -> List[str]:
        """
        检测变化
        
        Args:
            old_record: 旧记录
            new_record: 新记录
            
        Returns:
            List[str]: 变化列表
        """
        all_changes = []
        
        # 检测产品数量变化
        if old_record.product_count != new_record.product_count:
            all_changes.append(
                f"产品数量变化: {old_record.product_count} → {new_record.product_count}"
            )
        
        # 检测平均价格变化
        if old_record.avg_price > 0 and new_record.avg_price > 0:
            price_change_rate = abs(new_record.avg_price - old_record.avg_price) / old_record.avg_price
            if price_change_rate >= self.monitor_config.price_change_threshold:
                direction = "上涨" if new_record.avg_price > old_record.avg_price else "下降"
                all_changes.append(
                    f"平均价格{direction}: ¥{old_record.avg_price:.2f} → ¥{new_record.avg_price:.2f} "
                    f"({price_change_rate*100:.1f}%)"
                )
        
        # 检测SEO得分变化
        if abs(new_record.seo_score - old_record.seo_score) >= self.monitor_config.seo_score_change_threshold:
            direction = "提升" if new_record.seo_score > old_record.seo_score else "下降"
            all_changes.append(
                f"SEO得分{direction}: {old_record.seo_score:.1f} → {new_record.seo_score:.1f}"
            )
        
        # 检测标题变化
        if old_record.page_title != new_record.page_title:
            all_changes.append(f"页面标题变化")
        
        # 检测Meta描述变化
        if old_record.meta_description != new_record.meta_description:
            all_changes.append(f"Meta描述变化")
        
        # 检测内容变化
        if old_record.content_hash != new_record.content_hash:
            all_changes.append(f"页面内容发生变化")
        
        return all_changes
    
    async def send_change_alert(self, competitor_name: str, changes: List[str]):
        """
        发送变化预警
        
        Args:
            competitor_name: 竞品名称
            changes: 变化列表
        """
        if not changes:
            return
        
        subject = f"竞品监控预警 - {competitor_name}"
        
        content = f"""
        <h2>竞品变化检测报告</h2>
        <p><strong>竞品名称:</strong> {competitor_name}</p>
        <p><strong>检测时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h3>检测到的变化:</h3>
        <ul>
        {''.join(f'<li>{change}</li>' for change in changes)}
        </ul>
        
        <p><em>此邮件由竞品监控系统自动发送</em></p>
        """
        
        # 发送通知
        results = await self.notification_sender.send_alert(subject, content)
        
        # 记录发送结果
        for method, success in results.items():
            if success:
                self.logger.info(f"预警通知发送成功 ({method}): {competitor_name}")
            else:
                self.logger.error(f"预警通知发送失败 ({method}): {competitor_name}")
    
    async def run_monitoring_cycle(self):
        """
        运行一次监控周期
        """
        self.logger.info("开始监控周期")
        
        # 加载历史记录
        history = self.load_history()
        
        # 获取竞品列表
        competitors = self.config_manager.competitors
        
        if not competitors:
            self.logger.warning("没有配置竞品，跳过监控")
            return
        
        # 监控每个竞品
        for competitor in competitors:
            try:
                # 监控竞品
                new_record = await self.monitor_competitor(asdict(competitor))
                
                if new_record is None:
                    continue
                
                url = competitor.url
                
                # 检测变化
                if url in history:
                    old_record = history[url]
                    changes = await self.detect_changes(old_record, new_record)
                    new_record.changes_detected = changes
                    
                    # 发送预警
                    if changes:
                        await self.send_change_alert(competitor.name, changes)
                        self.logger.info(f"检测到 {len(changes)} 项变化: {competitor.name}")
                    else:
                        self.logger.info(f"未检测到变化: {competitor.name}")
                else:
                    self.logger.info(f"首次监控: {competitor.name}")
                
                # 更新历史记录
                history[url] = new_record
                
                # 添加延迟避免过于频繁的请求
                await asyncio.sleep(2)
                
            except Exception as e:
                self.logger.error(f"监控竞品出错 {competitor.name}: {e}")
        
        # 保存历史记录
        self.save_history(history)
        
        self.logger.info("监控周期完成")
    
    async def start_monitoring(self):
        """
        启动持续监控
        """
        self.logger.info(f"启动竞品监控，间隔: {self.monitor_config.monitor_interval_hours} 小时")
        
        while True:
            try:
                await self.run_monitoring_cycle()
                
                # 等待下一个监控周期
                sleep_seconds = self.monitor_config.monitor_interval_hours * 3600
                self.logger.info(f"等待下一个监控周期，{self.monitor_config.monitor_interval_hours} 小时后开始")
                await asyncio.sleep(sleep_seconds)
                
            except KeyboardInterrupt:
                self.logger.info("监控被用户中断")
                break
            except Exception as e:
                self.logger.error(f"监控出错: {e}")
                # 出错后等待1小时再重试
                await asyncio.sleep(3600)

async def main():
    """
    主函数
    """
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        monitor = CompetitorMonitor()
        
        if command == "start":
            # 启动持续监控
            await monitor.start_monitoring()
        elif command == "once":
            # 运行一次监控
            await monitor.run_monitoring_cycle()
        elif command == "config":
            # 显示配置
            print("当前监控配置:")
            print(json.dumps(asdict(monitor.monitor_config), ensure_ascii=False, indent=2))
        else:
            print("用法:")
            print("  python monitor.py start  # 启动持续监控")
            print("  python monitor.py once   # 运行一次监控")
            print("  python monitor.py config # 显示配置")
    else:
        print("竞品监控和预警系统")
        print("用法:")
        print("  python monitor.py start  # 启动持续监控")
        print("  python monitor.py once   # 运行一次监控")
        print("  python monitor.py config # 显示配置")

if __name__ == "__main__":
    asyncio.run(main())