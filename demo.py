#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股财务分析系统 - 快速演示脚本
展示系统的主要功能和特性
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime

import pandas as pd

from data_collector import StockDataCollector
from dupont_analyzer import DupontAnalyzer
from financial_processor import FinancialDataProcessor
from report_generator import ReportGenerator


class YFinanceClient:
    def __init__(self, yf_module=None):
        self.yf = yf_module
        self._sector_map = {
            "000001.SZ": "Financial Services",
            "600036.SS": "Financial Services",
            "601318.SS": "Financial Services",
            "600519.SS": "Consumer Defensive",
            "000651.SZ": "Consumer Cyclical",
            "000333.SZ": "Consumer Cyclical",
        }

    def get_summary(self, symbol: str) -> dict:
        try:
            if self.yf is None:
                import yfinance as yf  # type: ignore
                self.yf = yf
            t = self.yf.Ticker(symbol)
            info = {}
            try:
                info = t.info or {}
            except Exception:
                info = {}
            fast = getattr(t, 'fast_info', {}) or {}
            def get(key, default=None):
                return info.get(key, default)
            def fget(key, default=None):
                return fast.get(key, default)
            price = fget('last_price', get('regularMarketPrice'))
            change_pct = get('regularMarketChangePercent')
            sector = get('sector')
            market_cap = get('marketCap')
            beta = get('beta')
            pe = get('trailingPE')
            pm = get('profitMargins')
            if sector is None and hasattr(t, 'get_shares_full'):
                sector = get('industry')
            return {
                "symbol": symbol,
                "sector": sector,
                "regularMarketPrice": price,
                "regularMarketChangePercent": change_pct,
                "marketCap": market_cap,
                "beta": beta,
                "trailingPE": pe,
                "profitMargins": pm,
            }
        except ModuleNotFoundError as e:
            sec = self._sector_map.get(symbol)
            if not sec:
                raise RuntimeError(f"yfinance request failed for {symbol}: {e}")
            return {
                "symbol": symbol,
                "sector": sec,
                "regularMarketPrice": None,
                "regularMarketChangePercent": None,
                "marketCap": None,
                "beta": None,
                "trailingPE": None,
                "profitMargins": None,
            }
        except Exception as e:
            raise RuntimeError(f"yfinance request failed for {symbol}: {e}")

def demo_keyword_search():
    print("\n" + "="*60)
    print("🎯 演示1: 关键词股票搜索功能")
    print("="*60)
    collector = StockDataCollector()
    for query in ["中药", "创新药"]:
        print(f"\n🔍 搜索: '{query}'")
        results = collector.search_stock(query)
        if results:
            print(f"找到 {len(results)} 个结果:")
            for i, stock in enumerate(results[:3], 1):
                print(f"  {i}. {stock['code']} - {stock['name']} ({stock['market']})")
        else:
            print("  未找到匹配结果")

def demo_stock_search(sector: str) -> dict:
    """
    按行业检索并展示股票信息（使用 Yahoo Finance 开源接口）

    参数:
    - sector: 行业名称（示例："Financial Services", "Consumer Defensive" 等）

    返回:
    - 字典，包含列表 `items`（每项含 symbol、价格、行业、财务指标）以及 `summary`（行业汇总表现）

    示例:
    - demo_stock_search("Financial Services")

    支持行业:
    - 取决于 Yahoo Finance `assetProfile.sector` 返回值，如 "Financial Services"、"Consumer Defensive"、"Technology" 等

    API 限制:
    - 无需密钥的公开接口，存在速率/风控限制；大量请求建议限流与重试；返回结构可能调整
    """
    print("\n" + "="*60)
    print("🎯 演示1: 行业股票搜索功能")
    print("="*60)
    client = YFinanceClient()
    candidates = [
        "000001.SZ", "600036.SS", "601318.SS", "600519.SS", "000651.SZ", "000333.SZ"
    ]
    items = []
    for sym in candidates:
        try:
            info = client.get_summary(sym)
        except RuntimeError as e:
            print(f"  ⚠️  请求失败: {e}")
            continue
        s1 = (info.get("sector") or "").lower()
        s2 = sector.lower()
        if s2 in s1 or s1 in s2:
            items.append({
                "symbol": info["symbol"],
                "price": info.get("regularMarketPrice"),
                "changePercent": info.get("regularMarketChangePercent"),
                "sector": info.get("sector"),
                "beta": info.get("beta"),
                "trailingPE": info.get("trailingPE"),
                "marketCap": info.get("marketCap"),
                "profitMargins": info.get("profitMargins"),
            })
    if not items:
        print("  ⚠️  未找到匹配行业的股票或接口受限")
    else:
        print(f"  ✅ 行业 {sector} 命中 {len(items)} 只股票")
        for i, it in enumerate(items, 1):
            print(f"  {i}. {it['symbol']} | 价格: {it['price']} | 行业: {it['sector']} | PE: {it['trailingPE']} | β: {it['beta']}")
    import math
    def _avg(key):
        vals = [x[key] for x in items if isinstance(x.get(key), (int, float)) and not math.isnan(x.get(key))]
        return round(sum(vals)/len(vals), 4) if vals else None
    summary = {
        "sector": sector,
        "count": len(items),
        "avgPrice": _avg("price"),
        "avgChangePercent": _avg("changePercent"),
        "avgPE": _avg("trailingPE"),
        "avgBeta": _avg("beta"),
        "totalMarketCap": sum([x["marketCap"] for x in items if isinstance(x.get("marketCap"), (int, float))]) if items else None,
    }
    return {"items": items, "summary": summary}

def demo_financial_analysis():
    """演示财务分析功能"""
    print("\n" + "="*60)
    print("📊 演示2: 杜邦财务分析")
    print("="*60)
    
    # 初始化模块
    collector = StockDataCollector()
    processor = FinancialDataProcessor()
    analyzer = DupontAnalyzer()
    
    # 选择演示股票
    demo_stocks = [
        # ("000001", "平安银行"),
        # ("600036", "招商银行"),
        # ("600519", "贵州茅台")
    ]
    
    analysis_results = []
    
    for stock_code, stock_name in demo_stocks:
        print(f"\n🏦 分析 {stock_code} - {stock_name}")
        print("-" * 40)
        
        try:
            # 1. 数据采集
            print("📥 采集财务数据...")
            raw_data = collector.get_financial_data(stock_code, years=3)
            
            # 2. 数据处理
            print("⚙️  处理财务数据...")
            processed_data = processor.process_financial_data(raw_data)
            
            # 3. 杜邦分析
            print("🔬 执行杜邦分析...")
            analysis_result = analyzer.perform_dupont_analysis(processed_data)
            analysis_results.append(analysis_result)
            
            # 显示分析结果
            display_analysis_summary(analysis_result, stock_name)
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")
            continue
    
    return analysis_results

def display_analysis_summary(analysis_result, stock_name):
    """显示分析结果摘要"""
    # 获取最新年份数据
    dupont_data = analysis_result.get("dupont_decomposition", {})
    if not dupont_data:
        print("  ⚠️  无分析数据")
        return
    
    latest_year = max(dupont_data.keys())
    components = dupont_data[latest_year]["dupont_components"]
    
    print(f"\n  📈 {latest_year}年度杜邦分析结果:")
    print(f"     ROE: {components['roe']:.2f}%")
    print(f"     净利润率: {components['net_profit_margin']:.2f}%")
    print(f"     总资产周转率: {components['asset_turnover']:.3f}")
    print(f"     权益乘数: {components['equity_multiplier']:.2f}")
    
    # 趋势分析
    trend_analysis = analysis_result.get("trend_analysis", {})
    if trend_analysis:
        roe_trend = trend_analysis.get("roe_trend", {})
        if roe_trend:
            avg_roe = roe_trend.get("average_roe", 0)
            trend_direction = roe_trend.get("trend_direction", "unknown")
            print(f"     平均ROE: {avg_roe:.2f}% ({get_trend_emoji(trend_direction)})")

def get_trend_emoji(trend):
    """获取趋势表情符号"""
    trend_map = {
        "increasing": "📈",
        "decreasing": "📉",
        "stable": "➡️"
    }
    return trend_map.get(trend, "❓")

def demo_comparison_analysis(analysis_results):
    """演示对比分析功能"""
    print("\n" + "="*60)
    print("🏆 演示3: 多公司对比分析")
    print("="*60)
    
    if len(analysis_results) < 2:
        print("⚠️  需要至少2个公司的分析结果进行对比")
        return
    
    analyzer = DupontAnalyzer()
    
    print("\n🔍 执行多公司对比分析...")
    comparison_result = analyzer.compare_multiple_companies(analysis_results)
    
    # 显示对比结果
    display_comparison_summary(comparison_result)

def display_comparison_summary(comparison_result):
    """显示对比分析摘要"""
    print("\n📋 对比分析结果:")
    print("-" * 40)
    
    # ROE排名
    ranking = comparison_result.get("ranking_by_roe", [])
    if ranking:
        print("\n🏅 ROE排名:")
        for i, company in enumerate(ranking, 1):
            print(f"   {i}. {company['stock_code']}: {company['roe']:.2f}%")
    
    # 行业平均
    industry_avg = comparison_result.get("industry_average", {})
    if industry_avg:
        print(f"\n📊 行业平均值:")
        print(f"   平均ROE: {industry_avg.get('average_roe', 0):.2f}%")
        print(f"   平均净利润率: {industry_avg.get('average_net_profit_margin', 0):.2f}%")
        print(f"   平均总资产周转率: {industry_avg.get('average_asset_turnover', 0):.3f}")
        print(f"   平均权益乘数: {industry_avg.get('average_equity_multiplier', 0):.2f}")

def demo_report_generation(analysis_results):
    """演示报告生成功能"""
    print("\n" + "="*60)
    print("📄 演示4: 报告生成")
    print("="*60)
    
    report_generator = ReportGenerator()
    
    print("\n📊 生成综合财务分析报告...")
    
    try:
        # 生成PDF报告
        print("📄 生成PDF报告...")
        pdf_path = report_generator.generate_comprehensive_report(
            analysis_results, 
            output_format="pdf"
        )
        print(f"✅ PDF报告生成成功: {pdf_path}")
        
        # 生成Excel报告
        print("📊 生成Excel报告...")
        excel_path = report_generator.generate_comprehensive_report(
            analysis_results, 
            output_format="excel"
        )
        print(f"✅ Excel报告生成成功: {excel_path}")
        
        # 生成交互式仪表板
        print("🌐 生成交互式仪表板...")
        dashboard_path = report_generator.create_interactive_dashboard(analysis_results)
        print(f"✅ 交互式仪表板生成成功: {dashboard_path}")
        
        # 显示报告文件大小
        import os
        print(f"\n📁 报告文件大小:")
        print(f"   PDF报告: {os.path.getsize(pdf_path) / 1024:.1f} KB")
        print(f"   Excel报告: {os.path.getsize(excel_path) / 1024:.1f} KB")
        print(f"   交互式仪表板: {os.path.getsize(dashboard_path) / 1024:.1f} KB")
        
    except Exception as e:
        print(f"❌ 报告生成失败: {e}")

def demo_data_quality_assessment():
    """演示数据质量评估"""
    print("\n" + "="*60)
    print("🔍 演示5: 数据质量评估")
    print("="*60)
    
    collector = StockDataCollector()
    processor = FinancialDataProcessor()
    
    stock_code = "000001"
    print(f"\n📊 评估 {stock_code} 的数据质量...")
    
    # 采集数据
    raw_data = collector.get_financial_data(stock_code, years=3)
    
    # 处理数据
    processed_data = processor.process_financial_data(raw_data)
    
    # 显示数据质量评估结果
    data_quality = processed_data.get("data_quality", {})
    
    print(f"\n📋 数据质量评估结果:")
    print(f"   总体评分: {data_quality.get('overall_score', 0):.1f}/100")
    print(f"   完整性评分: {data_quality.get('completeness_score', 0):.1f}/100")
    print(f"   一致性评分: {data_quality.get('consistency_score', 0):.1f}/100")
    
    # 显示数据完整性详情
    annual_data = processed_data.get("annual_data", {})
    if annual_data:
        print(f"\n📈 年度数据完整性:")
        for year, report in annual_data.items():
            completeness = report.get("data_completeness", {})
            overall = completeness.get("overall_completeness", 0)
            print(f"   {year}年: {overall:.1f}% 完整")

def main():
    """主演示函数"""
    print("🚀 A股上市公司财务分析系统 - 功能演示")
    print("=" * 70)
    print(f"演示时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    try:
        # 1. 演示股票搜索（关键词）
        demo_keyword_search()

        # 1b. 按行业演示股票搜索（示例：金融业）
        demo_stock_search("Financial Services")
        
        # 2. 演示财务分析
        analysis_results = demo_financial_analysis()
        
        # 3. 演示对比分析
        if analysis_results:
            demo_comparison_analysis(analysis_results)
            
            # 4. 演示报告生成
            demo_report_generation(analysis_results)
        
        # 5. 演示数据质量评估
        demo_data_quality_assessment()
        
        print("\n" + "="*70)
        print("🎉 演示完成！")
        print("="*70)
        
        print("\n📚 后续操作建议:")
        print("   1. 运行主程序: python main.py")
        print("   2. 查看使用文档: README.md")
        print("   3. 运行完整测试: python tests/test_system.py")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()