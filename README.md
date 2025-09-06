# 🕷️ 智能竞品分析工具

一个基于 Crawl4AI 的专业竞品数据采集和分析工具，集成产品信息提取、SEO分析和智能报告生成功能。

## ✨ 功能特点

### 🔍 核心爬取功能
- **智能产品链接提取**: 自动识别和提取产品相关页面链接
- **Markdown格式保存**: 将网页内容转换为易读的Markdown格式
- **自动图片下载**: 下载并本地化存储网页中的图片
- **多语言支持**: 支持中英文产品关键词识别
- **结构化存储**: 按页面标题创建独立文件夹存储内容
- **深度爬取**: 支持多层级页面爬取
- **智能去重**: 避免重复爬取相同页面

### 🛍️ 产品分析功能
- **产品信息提取**: 自动提取产品名称、价格、描述、规格等
- **品牌识别**: 识别产品品牌和型号信息
- **库存状态**: 检测产品可用性和库存状态
- **评价分析**: 提取用户评价和评分信息
- **图片收集**: 收集产品相关图片链接

### 📊 SEO分析功能
- **页面SEO指标**: 分析标题、Meta描述、标题结构等
- **关键词分析**: 提取关键词并计算密度
- **链接分析**: 分析内外部链接结构
- **内容质量**: 评估页面内容质量和结构
- **SEO评分**: 综合评估页面SEO表现

### 📈 报告生成功能
- **多格式报告**: 支持JSON、Excel、Markdown格式
- **数据可视化**: 生成图表和统计信息
- **竞品对比**: 横向对比多个竞品数据
- **优化建议**: 提供SEO和产品优化建议

## 🛠️ 安装步骤

### 1. 系统要求

- **Python**: 3.8 或更高版本
- **操作系统**: Windows 10/11, macOS 10.14+, Ubuntu 18.04+
- **内存**: 建议 4GB 以上
- **磁盘空间**: 至少 2GB 可用空间

### 2. 检查 Python 环境

```bash
# 检查 Python 版本
python --version
# 或者
python3 --version

# 检查 pip 版本
pip --version
```

如果未安装 Python，请从 [Python 官网](https://www.python.org/downloads/) 下载并安装。

### 3. 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv crawl4ai_env

# 激活虚拟环境
# Windows:
crawl4ai_env\Scripts\activate
# macOS/Linux:
source crawl4ai_env/bin/activate
```

### 4. 安装依赖包

#### 方法一：使用 requirements.txt（推荐）

```bash
# 升级 pip 到最新版本
pip install --upgrade pip

# 一键安装所有依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器（必需）
python -m playwright install

# 安装 Playwright 系统依赖（Linux 用户）
python -m playwright install-deps
```

#### 方法二：分步安装

```bash
# 1. 安装核心爬虫框架
pip install crawl4ai>=0.2.0

# 2. 安装异步和网络库
pip install aiohttp>=3.8.0 aiofiles>=23.0.0 requests>=2.31.0

# 3. 安装浏览器自动化
pip install playwright>=1.40.0
python -m playwright install

# 4. 安装数据处理库
pip install pandas>=2.0.0 numpy>=1.24.0 openpyxl>=3.1.0

# 5. 安装文本处理库
pip install beautifulsoup4>=4.12.0 lxml>=4.9.0 jieba>=0.42.1

# 6. 安装可视化库
pip install matplotlib>=3.7.0 seaborn>=0.12.0 wordcloud>=1.9.2

# 7. 安装机器学习库
pip install scikit-learn>=1.3.0

# 8. 安装其他工具库
pip install loguru>=0.7.0 jinja2>=3.1.0 click>=8.1.0 tqdm>=4.65.0
```

### 5. 验证安装

```bash
# 运行功能演示脚本
python demo_features.py

# 或运行测试脚本
python test_app.py
```

### 6. 常见问题解决

#### 问题1：Playwright 安装失败
```bash
# 手动下载浏览器
python -m playwright install chromium
# 或指定镜像源
pip install playwright -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 问题2：中文分词库 jieba 安装问题
```bash
# 使用国内镜像源
pip install jieba -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 问题3：机器学习库安装缓慢
```bash
# 使用清华大学镜像源
pip install scikit-learn numpy -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 问题4：编码问题
如果遇到 `UnicodeDecodeError` 错误，请确保：
```bash
# 设置环境变量（Windows）
set PYTHONIOENCODING=utf-8

# 或在命令行中指定编码
chcp 65001
pip install -r requirements.txt
```

#### 问题5：依赖冲突
```bash
# 清理pip缓存
pip cache purge

# 强制重新安装
pip install --force-reinstall -r requirements.txt
```

## 🚀 使用方法

### 🎯 快速开始

#### 1. 命令行模式（推荐）

```bash
# 分析单个竞品网站
python run_analysis.py --url https://competitor.com --name "竞品A"

# 批量分析配置文件中的竞品
python run_analysis.py --batch

# 添加竞品到配置文件
python run_analysis.py --add-competitor "竞品B" "https://competitor-b.com" --industry "电子产品" --priority 5

# 查看所有竞品
python run_analysis.py --list-competitors

# 查看当前配置
python run_analysis.py --config
```

#### 2. 交互式模式

```bash
# 启动交互式界面
python run_analysis.py
```

#### 3. 编程接口

```python
import asyncio
from enhanced_crawler import EnhancedCompetitorCrawler

async def analyze_competitor():
    # 创建增强版爬取器
    crawler = EnhancedCompetitorCrawler(
        max_depth=3, 
        enable_analysis=True
    )
    
    # 开始分析
    await crawler.start_crawling(
        "https://competitor.com", 
        "竞品名称"
    )
    
    # 查看结果
    results = crawler.analysis_results
    print(f"发现产品: {len(results['products'])}个")
    print(f"SEO分析: {len(results['seo_metrics'])}个页面")

# 运行分析
asyncio.run(analyze_competitor())
```

### 📋 配置管理

#### 创建配置文件

```python
from config import ConfigManager

# 创建配置管理器
config = ConfigManager()

# 添加竞品
config.add_competitor(
    name="竞品A",
    url="https://competitor-a.com",
    industry="电子产品",
    priority=5
)

# 自定义爬取配置
config.crawler_config.max_depth = 2
config.crawler_config.enable_product_analysis = True
config.crawler_config.enable_seo_analysis = True

# 保存配置
config.save_config()
```

### 基本使用

1. **下载项目文件**
   
   将 `main.py` 文件下载到您的工作目录。

2. **运行爬虫**
   
   ```bash
   python main.py
   ```

3. **输入参数**
   
   程序启动后会提示您输入：
   - **起始 URL**（必填）：要爬取的网站首页地址
   - **最大深度**（可选，默认为4）：爬取的最大层级深度

### 使用示例

```
🌐 深度网页爬虫启动
============================================================
请输入要爬取的起始URL: https://example.com
请输入最大爬取深度 (默认: 4): 3

🚀 开始爬取...
起始URL: https://example.com
最大深度: 3
============================================================
```

## 📁 输出结构

### 基础爬取输出

所有爬取的内容将保存在 `downloads/` 目录下：

```
downloads/
├── 页面标题1/
│   ├── content.md          # 页面内容（Markdown格式）
│   ├── images/             # 页面图片
│   │   ├── image1.jpg
│   │   └── image2.png
│   └── links.txt           # 提取的链接列表
├── 页面标题2/
│   ├── content.md
│   ├── images/
│   └── links.txt
└── ...
```

### 分析报告输出

```
reports/
├── 竞品A_20241201_143022_analysis.json     # JSON格式详细数据
├── 竞品A_20241201_143022_analysis.xlsx     # Excel格式报告
├── 竞品A_20241201_143022_analysis.md       # Markdown格式报告
├── 竞品B_20241201_150315_analysis.json
├── 竞品B_20241201_150315_analysis.xlsx
└── 竞品B_20241201_150315_analysis.md
```

### 配置文件

```
├── competitor_config.json   # 竞品配置文件
├── sample_config.json      # 示例配置文件
└── requirements.txt        # 依赖包列表
```

### 内容文件格式

每个 `content.md` 文件包含：
- 页面标题
- 来源 URL
- 完整的页面内容（Markdown 格式）
- 本地化的图片链接

## ⚙️ 配置选项

### 基础配置

```python
from config import ConfigManager

config = ConfigManager()

# 爬取配置
config.crawler_config.max_depth = 3              # 最大爬取深度
config.crawler_config.max_pages = 50             # 最大页面数
config.crawler_config.delay_between_requests = 1.0  # 请求间隔
config.crawler_config.timeout = 30              # 请求超时

# 功能开关
config.crawler_config.enable_product_analysis = True   # 产品分析
config.crawler_config.enable_seo_analysis = True       # SEO分析
config.crawler_config.enable_image_download = True     # 图片下载

# 报告配置
config.crawler_config.generate_json_report = True      # JSON报告
config.crawler_config.generate_excel_report = True     # Excel报告
config.crawler_config.generate_markdown_report = True  # Markdown报告
```

### 产品分析配置

```python
# 产品识别关键词
config.product_config.product_keywords = [
    'product', 'item', '产品', '商品', 'goods'
]

# 价格识别关键词
config.product_config.price_keywords = [
    'price', 'cost', '价格', '价钱', '售价'
]

# 分析选项
config.product_config.extract_specifications = True    # 提取规格
config.product_config.extract_features = True          # 提取特性
config.product_config.extract_reviews = True           # 提取评价
```

### SEO分析配置

```python
# SEO分析选项
config.seo_config.analyze_title_tags = True        # 标题分析
config.seo_config.analyze_meta_description = True  # Meta描述
config.seo_config.analyze_keywords = True          # 关键词分析
config.seo_config.analyze_links = True             # 链接分析

# 关键词配置
config.seo_config.min_keyword_length = 2           # 最小关键词长度
config.seo_config.max_keywords = 50                # 最大关键词数
config.seo_config.keyword_density_threshold = 3.0  # 密度阈值
```

### 支持的产品关键词

程序会自动识别包含以下关键词的部分：
- 中文：产品中心、产品、产品列表、商品
- 英文：products、product center、product list

### 爬取深度说明

- **深度 1**：仅爬取起始页面
- **深度 2**：爬取起始页面 + 直接链接的页面
- **深度 3**：爬取前两层 + 第三层页面
- **深度 4+**：递归爬取更深层级

⚠️ **注意**：深度过大可能导致爬取时间很长，建议从较小深度开始测试。

## 📊 报告示例

### JSON报告格式

```json
{
  "analysis_summary": {
    "competitor_name": "竞品A",
    "analysis_date": "2024-12-01T14:30:22",
    "total_pages_analyzed": 25,
    "products_found": 18,
    "seo_score": 78.5
  },
  "products": [
    {
      "name": "智能手机X1",
      "price": "¥2999",
      "brand": "品牌A",
      "category": "智能手机",
      "specifications": {
        "屏幕尺寸": "6.1英寸",
        "内存": "8GB",
        "存储": "128GB"
      },
      "features": [
        "5G网络",
        "无线充电",
        "防水设计"
      ],
      "availability": "有库存",
      "rating": 4.5,
      "review_count": 1250,
      "images": [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg"
      ],
      "url": "https://competitor.com/product/smartphone-x1"
    }
  ],
  "seo_analysis": {
    "page_metrics": [
      {
        "url": "https://competitor.com/",
        "title": "竞品A官网 - 智能设备领导者",
        "title_length": 15,
        "meta_description": "专业的智能设备制造商...",
        "meta_description_length": 120,
        "h1_count": 1,
        "h2_count": 5,
        "internal_links": 25,
        "external_links": 8,
        "seo_score": 85.2
      }
    ],
    "keyword_analysis": {
      "top_keywords": [
        {"keyword": "智能手机", "frequency": 15, "density": 2.3},
        {"keyword": "科技", "frequency": 12, "density": 1.8}
      ]
    }
  }
}
```

### Excel报告内容

- **产品概览表**: 产品名称、价格、品牌、类别等基本信息
- **SEO分析表**: 页面SEO指标和评分
- **关键词分析表**: 关键词频率和密度统计
- **竞品对比表**: 多个竞品的横向对比数据
- **图表**: 价格分布、SEO评分等可视化图表

### Markdown报告示例

```markdown
# 竞品A 分析报告

## 📊 分析概览

- **分析时间**: 2024-12-01 14:30:22
- **页面总数**: 25
- **产品数量**: 18
- **SEO评分**: 78.5/100

## 🛍️ 产品分析

### 产品分布

| 类别 | 数量 | 平均价格 |
|------|------|----------|
| 智能手机 | 8 | ¥2,850 |
| 平板电脑 | 5 | ¥1,680 |
| 智能手表 | 5 | ¥1,200 |

### 热门产品

1. **智能手机X1** - ¥2,999
   - 评分: 4.5/5 (1,250条评价)
   - 特色: 5G网络, 无线充电, 防水设计

## 📈 SEO分析

### 页面质量

- **标题优化率**: 85%
- **Meta描述完整率**: 92%
- **H1标签使用率**: 100%

### 关键词分析

| 关键词 | 频率 | 密度 |
|--------|------|------|
| 智能手机 | 15 | 2.3% |
| 科技 | 12 | 1.8% |

## 💡 优化建议

1. **产品页面**: 增加产品规格对比功能
2. **SEO优化**: 优化长尾关键词布局
3. **用户体验**: 改进移动端页面加载速度
```

## 🚀 高级功能

### 批量竞品分析

```python
import asyncio
from enhanced_crawler import BatchAnalyzer

async def batch_analysis():
    analyzer = BatchAnalyzer()
    
    # 添加多个竞品
    competitors = [
        {"name": "竞品A", "url": "https://competitor-a.com"},
        {"name": "竞品B", "url": "https://competitor-b.com"},
        {"name": "竞品C", "url": "https://competitor-c.com"}
    ]
    
    # 并行分析
    results = await analyzer.analyze_competitors(competitors)
    
    # 生成对比报告
    comparison_report = analyzer.generate_comparison_report(results)
    
    return comparison_report

# 运行批量分析
results = asyncio.run(batch_analysis())
```

### 定时监控

```python
from scheduler import CompetitorMonitor

# 创建监控器
monitor = CompetitorMonitor()

# 添加监控任务
monitor.add_monitoring_task(
    competitor_name="竞品A",
    url="https://competitor-a.com",
    frequency="daily",  # daily, weekly, monthly
    alert_on_changes=True
)

# 启动监控
monitor.start_monitoring()
```

### 数据导出和集成

```python
from exporters import DataExporter

exporter = DataExporter()

# 导出到不同格式
exporter.export_to_csv(results, "competitor_data.csv")
exporter.export_to_json(results, "competitor_data.json")
exporter.export_to_excel(results, "competitor_analysis.xlsx")

# 集成到数据库
exporter.export_to_database(results, connection_string)

# 发送到API
exporter.send_to_api(results, api_endpoint, api_key)
```

### 自定义分析规则

```python
from analyzers import CustomAnalyzer

# 创建自定义分析器
analyzer = CustomAnalyzer()

# 添加自定义产品识别规则
analyzer.add_product_rule(
    name="电子产品识别",
    selectors=[".product-item", ".electronics"],
    required_fields=["name", "price"],
    optional_fields=["brand", "model"]
)

# 添加自定义SEO规则
analyzer.add_seo_rule(
    name="标题长度检查",
    condition=lambda title: len(title) < 60,
    weight=0.2,
    message="标题长度建议在60字符以内"
)
```

## 🔧 技术特性

### 智能内容识别

- **AI驱动的内容分析**: 使用机器学习算法识别产品信息
- **多语言NLP处理**: 支持中英文自然语言处理
- **语义分析**: 理解页面内容的语义结构
- **实体识别**: 自动识别品牌、型号、价格等实体

### 高性能爬取引擎

- **异步并发处理**: 支持多线程并发爬取
- **智能限流**: 自动调节请求频率避免被封
- **断点续传**: 支持中断后继续爬取
- **缓存机制**: 避免重复请求相同内容

### 反反爬虫技术

- **User-Agent轮换**: 模拟不同浏览器访问
- **代理IP支持**: 支持代理池轮换
- **请求头随机化**: 随机化HTTP请求头
- **行为模拟**: 模拟真实用户浏览行为

### 智能链接提取

- 自动识别产品相关部分
- 过滤图片链接和无效链接
- 支持多行链接格式
- 智能去重避免重复爬取

### 图片处理

- 自动下载页面中的所有图片
- 支持多种图片格式（PNG、JPG、SVG等）
- 自动重命名避免文件名冲突
- 更新 Markdown 中的图片链接为本地路径

### 错误处理

- 网络超时自动重试
- 无效链接跳过处理
- 详细的错误日志输出
- 优雅的异常处理

## 📊 使用统计

工具会自动统计以下信息：
- 爬取的页面数量
- 保存的文件数量  
- 下载的图片数量
- 提取的产品链接数量
- 发现的产品数量
- SEO分析页面数
- 生成的报告数量
- 爬取耗时

## ❓ 常见问题

### Q: 如何开始第一次分析？
A: 推荐使用交互式模式：直接运行 `python run_analysis.py`，然后按照提示操作。

### Q: 分析结果不准确怎么办？
A: 可以通过配置文件调整产品识别关键词和SEO分析参数，或者使用自定义分析规则。

### Q: 如何批量分析多个竞品？
A: 先使用 `--add-competitor` 添加竞品到配置文件，然后使用 `--batch` 进行批量分析。

### Q: 报告格式可以自定义吗？
A: 支持JSON、Excel、Markdown三种格式，可以通过配置文件选择需要的格式。

### Q: 如何提高爬取成功率？
A: 适当增加请求间隔、使用代理IP、配置User-Agent轮换等反反爬虫措施。

### Q: 支持哪些类型的网站？
A: 支持大部分电商网站、企业官网、产品展示网站等，对于特殊网站可能需要自定义配置。

### Q: 如何处理大型网站？
A: 建议设置合理的最大页面数和爬取深度，使用增量爬取和缓存机制。

### Q: 数据可以导出到其他系统吗？
A: 支持多种导出格式，包括CSV、JSON、Excel，也可以集成到数据库或通过API发送。

## 🔒 隐私和合规

### 使用须知

- ✅ **合法使用**: 仅爬取公开可访问的信息
- ✅ **尊重robots.txt**: 遵守网站的爬虫协议
- ✅ **合理频率**: 避免对目标网站造成负担
- ✅ **数据保护**: 妥善保管爬取的数据
- ❌ **禁止**: 爬取个人隐私信息或受版权保护的内容

### 免责声明

本工具仅供学习和合法的竞品分析使用。用户需要：
- 遵守相关法律法规
- 尊重网站的使用条款
- 承担使用本工具的法律责任

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

### 贡献指南

1. **Fork 本仓库**
2. **创建特性分支**: `git checkout -b feature/AmazingFeature`
3. **提交修改**: `git commit -m 'Add some AmazingFeature'`
4. **推送分支**: `git push origin feature/AmazingFeature`
5. **创建 Pull Request**

### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/your-username/competitor-analysis-tool.git
cd competitor-analysis-tool

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装开发依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 运行测试
python -m pytest tests/

# 代码格式化
black .
flake8 .
```

### 贡献类型

- 🐛 **Bug修复**: 修复现有功能的问题
- ✨ **新功能**: 添加新的分析功能或改进
- 📚 **文档**: 改进文档和示例
- 🎨 **UI/UX**: 改进用户界面和体验
- ⚡ **性能**: 优化爬取速度和资源使用
- 🔧 **工具**: 改进开发工具和流程

## 🌟 致谢

感谢以下开源项目：

- [Crawl4AI](https://github.com/unclecode/crawl4ai) - 核心爬虫框架
- [Playwright](https://playwright.dev/) - 浏览器自动化
- [Pandas](https://pandas.pydata.org/) - 数据分析
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) - HTML解析

## 📞 联系我们

- 📧 **邮箱**: your-email@example.com
- 💬 **讨论**: [GitHub Discussions](https://github.com/your-username/competitor-analysis-tool/discussions)
- 🐛 **问题反馈**: [GitHub Issues](https://github.com/your-username/competitor-analysis-tool/issues)
- 📖 **文档**: [在线文档](https://your-docs-site.com)

---

⭐ **如果这个项目对你有帮助，请给它一个星标！**

🚀 **让竞品分析变得更简单、更智能！**

**注意**：请合理使用爬虫工具，遵守网站的使用条款和法律法规。
