#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用功能综合测试脚本
功能：测试整个竞品分析工具的各项功能
作者：AI助手
"""

import asyncio
import sys
from pathlib import Path

def test_module_imports():
    """
    测试所有模块的导入
    """
    print("🧪 测试模块导入...")
    print("=" * 50)
    
    modules = [
        ('enhanced_crawler', '增强爬虫模块'),
        ('product_analyzer', '产品分析模块'),
        ('seo_analyzer', 'SEO分析模块'),
        ('keyword_analyzer', '关键词分析模块'),
        ('tech_analyzer', '技术分析模块'),
        ('report_generator', '报告生成模块'),
        ('data_export', '数据导出模块'),
        ('visualization', '可视化模块'),
        ('config', '配置管理模块'),
        ('monitor', '监控模块')
    ]
    
    success_count = 0
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name}")
            success_count += 1
        except ImportError as e:
            print(f"❌ {display_name}: {e}")
        except Exception as e:
            print(f"⚠️  {display_name}: {e}")
    
    print(f"\n📊 模块导入结果: {success_count}/{len(modules)} 成功")
    return success_count == len(modules)

def test_core_functionality():
    """
    测试核心功能
    """
    print("\n🔧 测试核心功能...")
    print("=" * 50)
    
    try:
        # 测试配置管理
        from config import ConfigManager
        config = ConfigManager("test_config.json")
        print("✅ 配置管理功能正常")
        
        # 测试产品分析器
        from product_analyzer import ProductAnalyzer
        product_analyzer = ProductAnalyzer()
        print("✅ 产品分析器初始化成功")
        
        # 测试SEO分析器
        from seo_analyzer import SEOAnalyzer
        seo_analyzer = SEOAnalyzer()
        print("✅ SEO分析器初始化成功")
        
        # 测试技术分析器
        from tech_analyzer import TechAnalyzer
        tech_analyzer = TechAnalyzer()
        print("✅ 技术分析器初始化成功")
        
        # 测试数据导出
        from data_export import FileExporter, ExportConfig
        export_config = ExportConfig()
        exporter = FileExporter(export_config)
        print("✅ 数据导出功能正常")
        
        return True
        
    except Exception as e:
        print(f"❌ 核心功能测试失败: {e}")
        return False

def test_file_structure():
    """
    测试文件结构
    """
    print("\n📁 检查文件结构...")
    print("=" * 50)
    
    required_files = [
        'main.py',
        'demo.py', 
        'run_analysis.py',
        'enhanced_crawler.py',
        'product_analyzer.py',
        'seo_analyzer.py',
        'tech_analyzer.py',
        'keyword_analyzer.py',
        'report_generator.py',
        'data_export.py',
        'visualization.py',
        'config.py',
        'monitor.py',
        'requirements.txt'
    ]
    
    missing_files = []
    for file_name in required_files:
        file_path = Path(file_name)
        if file_path.exists():
            print(f"✅ {file_name}")
        else:
            print(f"❌ {file_name} (缺失)")
            missing_files.append(file_name)
    
    if missing_files:
        print(f"\n⚠️  缺失文件: {', '.join(missing_files)}")
        return False
    else:
        print("\n✅ 所有必需文件都存在")
        return True

def test_reports_generation():
    """
    测试报告生成
    """
    print("\n📊 检查报告生成...")
    print("=" * 50)
    
    reports_dir = Path('reports')
    if reports_dir.exists():
        report_files = list(reports_dir.glob('*.json')) + list(reports_dir.glob('*.xlsx')) + list(reports_dir.glob('*.md'))
        if report_files:
            print(f"✅ 发现 {len(report_files)} 个报告文件")
            for report_file in report_files[:5]:  # 显示前5个
                print(f"   📄 {report_file.name}")
            if len(report_files) > 5:
                print(f"   ... 还有 {len(report_files) - 5} 个文件")
            return True
        else:
            print("⚠️  reports目录存在但无报告文件")
            return False
    else:
        print("⚠️  reports目录不存在")
        return False

def main():
    """
    主测试函数
    """
    print("🎯 竞品分析工具 - 功能测试")
    print("=" * 60)
    print("本测试将验证应用的各项功能是否正常工作")
    print("=" * 60)
    
    test_results = []
    
    # 测试模块导入
    test_results.append(test_module_imports())
    
    # 测试文件结构
    test_results.append(test_file_structure())
    
    # 测试核心功能
    test_results.append(test_core_functionality())
    
    # 测试报告生成
    test_results.append(test_reports_generation())
    
    # 总结测试结果
    print("\n" + "=" * 60)
    print("📋 测试结果总结")
    print("=" * 60)
    
    passed_tests = sum(test_results)
    total_tests = len(test_results)
    
    test_names = [
        "模块导入测试",
        "文件结构检查", 
        "核心功能测试",
        "报告生成检查"
    ]
    
    for i, (test_name, result) in enumerate(zip(test_names, test_results)):
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{i+1}. {test_name}: {status}")
    
    print(f"\n📊 总体结果: {passed_tests}/{total_tests} 测试通过")
    
    if passed_tests == total_tests:
        print("🎉 所有测试通过！应用功能正常")
        return 0
    else:
        print("⚠️  部分测试失败，请检查相关功能")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👋 测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 测试运行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)