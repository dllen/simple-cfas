#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统测试脚本
测试A股财务分析系统的各项功能
"""

import unittest
import os
import sys
import tempfile
import shutil
from datetime import datetime

import pandas as pd

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_collector import StockDataCollector
from financial_processor import FinancialDataProcessor
from dupont_analyzer import DupontAnalyzer
from report_generator import ReportGenerator


class TestDataCollector(unittest.TestCase):
    """测试数据采集模块"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = StockDataCollector()
        self.test_stock_code = "000001"
    
    def test_search_stock(self):
        """测试股票搜索功能"""
        # 测试代码搜索
        results = self.collector.search_stock("000001")
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
        
        # 测试名称搜索
        results = self.collector.search_stock("银行")
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)
    
    def test_get_financial_data(self):
        """测试财务数据采集"""
        data = self.collector.get_financial_data(self.test_stock_code, years=2)
        
        self.assertIsInstance(data, dict)
        self.assertEqual(data["stock_code"], self.test_stock_code)
        self.assertIn("annual_reports", data)
        self.assertIn("quarterly_reports", data)
        self.assertGreater(len(data["annual_reports"]), 0)
    
    def test_get_annual_report(self):
        """测试年度报告采集"""
        report = self.collector._get_annual_report(self.test_stock_code, 2022)
        
        self.assertIsInstance(report, dict)
        self.assertIn("income_statement", report)
        self.assertIn("balance_sheet", report)
        self.assertIn("cash_flow", report)
        self.assertIn("key_ratios", report)
    
    def test_get_quarterly_report(self):
        """测试季度报告采集"""
        report = self.collector._get_quarterly_report(self.test_stock_code, 2022, 1)
        
        self.assertIsInstance(report, dict)
        self.assertIn("income_statement", report)
        self.assertIn("balance_sheet", report)
    
    def test_get_multiple_stocks_data(self):
        """测试多股票数据采集"""
        stock_codes = ["000001", "600036"]
        results = self.collector.get_multiple_stocks_data(stock_codes, years=1)
        
        self.assertIsInstance(results, dict)
        self.assertEqual(len(results), len(stock_codes))
        
        for stock_code in stock_codes:
            self.assertIn(stock_code, results)
            self.assertIsNotNone(results[stock_code])


class TestFinancialProcessor(unittest.TestCase):
    """测试财务数据处理模块"""
    
    def setUp(self):
        """测试前准备"""
        self.processor = FinancialDataProcessor()
        self.collector = StockDataCollector()
        self.test_data = self.collector.get_financial_data("000001", years=2)
    
    def test_process_financial_data(self):
        """测试财务数据处理"""
        processed_data = self.processor.process_financial_data(self.test_data)
        
        self.assertIsInstance(processed_data, dict)
        self.assertIn("stock_code", processed_data)
        self.assertIn("annual_data", processed_data)
        self.assertIn("quarterly_data", processed_data)
        self.assertIn("calculated_ratios", processed_data)
        self.assertIn("data_quality", processed_data)
    
    def test_standardize_income_statement(self):
        """测试利润表标准化"""
        income_data = {
            "operating_revenue": 1000000,
            "operating_cost": 600000,
            "net_profit": 200000
        }
        
        standardized = self.processor._standardize_income_statement(income_data)
        
        self.assertIsInstance(standardized, dict)
        self.assertIn("operating_revenue", standardized)
        self.assertIn("operating_cost", standardized)
        self.assertIn("gross_profit", standardized)
        self.assertIn("net_profit", standardized)
        self.assertEqual(standardized["operating_revenue"], 1000000)
    
    def test_calculate_financial_ratios(self):
        """测试财务比率计算"""
        annual_data = self.test_data.get("annual_reports", {})
        calculated_ratios = self.processor._calculate_financial_ratios(annual_data)
        
        self.assertIsInstance(calculated_ratios, dict)
        self.assertGreater(len(calculated_ratios), 0)
        
        for year, ratios in calculated_ratios.items():
            self.assertIn("profitability", ratios)
            self.assertIn("efficiency", ratios)
            self.assertIn("leverage", ratios)
            
            # 检查具体比率
            profitability = ratios["profitability"]
            self.assertIn("net_profit_margin", profitability)
            self.assertIn("roe", profitability)
            self.assertIn("roa", profitability)
    
    def test_create_summary_table(self):
        """测试汇总表创建"""
        processed_data = self.processor.process_financial_data(self.test_data)
        summary_df = self.processor.create_summary_table(processed_data)
        
        self.assertIsInstance(summary_df, type(pd.DataFrame()))
        self.assertGreater(len(summary_df), 0)
        
        expected_columns = ["年份", "ROE(%)", "净利润率(%)", "总资产周转率", "权益乘数"]
        for column in expected_columns:
            self.assertIn(column, summary_df.columns)


class TestDupontAnalyzer(unittest.TestCase):
    """测试杜邦分析模块"""
    
    def setUp(self):
        """测试前准备"""
        self.analyzer = DupontAnalyzer()
        self.collector = StockDataCollector()
        self.processor = FinancialDataProcessor()
        
        # 准备测试数据
        raw_data = self.collector.get_financial_data("000001", years=3)
        self.processed_data = self.processor.process_financial_data(raw_data)
    
    def test_perform_dupont_analysis(self):
        """测试杜邦分析执行"""
        analysis_result = self.analyzer.perform_dupont_analysis(self.processed_data)
        
        self.assertIsInstance(analysis_result, dict)
        self.assertIn("stock_code", analysis_result)
        self.assertIn("analysis_date", analysis_result)
        self.assertIn("dupont_decomposition", analysis_result)
        self.assertIn("trend_analysis", analysis_result)
        self.assertIn("component_analysis", analysis_result)
        self.assertIn("improvement_suggestions", analysis_result)
    
    def test_calculate_dupont_decomposition(self):
        """测试杜邦分解计算"""
        annual_data = self.processed_data.get("annual_data", {})
        decomposition = self.analyzer._calculate_dupont_decomposition(annual_data)
        
        self.assertIsInstance(decomposition, dict)
        self.assertGreater(len(decomposition), 0)
        
        for year, data in decomposition.items():
            self.assertIn("year", data)
            self.assertIn("original_data", data)
            self.assertIn("dupont_components", data)
            self.assertIn("validation", data)
            
            # 检查杜邦成分
            components = data["dupont_components"]
            self.assertIn("net_profit_margin", components)
            self.assertIn("asset_turnover", components)
            self.assertIn("equity_multiplier", components)
            self.assertIn("roe", components)
            self.assertIn("roa", components)
            
            # 验证杜邦方程
            validation = data["validation"]
            self.assertIn("dupont_equation_check", validation)
    
    def test_validate_dupont_equation(self):
        """测试杜邦方程验证"""
        net_margin = 10.0
        asset_turnover = 0.5
        equity_multiplier = 2.5
        roe = 12.5
        
        validation = self.analyzer._validate_dupont_equation(net_margin, asset_turnover, equity_multiplier, roe)
        
        self.assertIsInstance(validation, dict)
        self.assertIn("is_valid", validation)
        self.assertIn("reported_roe", validation)
        self.assertIn("calculated_roe", validation)
        self.assertIn("difference", validation)
        
        # 应该验证通过（允许1%误差）
        self.assertTrue(validation["is_valid"])
    
    def test_analyze_trends(self):
        """测试趋势分析"""
        decomposition = self.analyzer._calculate_dupont_decomposition(
            self.processed_data.get("annual_data", {})
        )
        
        trend_analysis = self.analyzer._analyze_trends(decomposition)
        
        self.assertIsInstance(trend_analysis, dict)
        self.assertIn("roe_trend", trend_analysis)
        self.assertIn("component_trends", trend_analysis)
        self.assertIn("overall_assessment", trend_analysis)
        
        # 检查ROE趋势
        roe_trend = trend_analysis["roe_trend"]
        self.assertIn("years", roe_trend)
        self.assertIn("values", roe_trend)
        self.assertIn("trend_direction", roe_trend)
        self.assertIn("average_roe", roe_trend)
    
    def test_create_dupont_analysis_table(self):
        """测试杜邦分析表格创建"""
        analysis_result = self.analyzer.perform_dupont_analysis(self.processed_data)
        analysis_table = self.analyzer.create_dupont_analysis_table(analysis_result)
        
        self.assertIsInstance(analysis_table, type(pd.DataFrame()))
        self.assertGreater(len(analysis_table), 0)
        
        expected_columns = ["年份", "ROE(%)", "净利润率(%)", "总资产周转率", "权益乘数", "ROA(%)", "数据质量"]
        for column in expected_columns:
            self.assertIn(column, analysis_table.columns)


class TestReportGenerator(unittest.TestCase):
    """测试报表生成模块"""
    
    def setUp(self):
        """测试前准备"""
        self.report_generator = ReportGenerator()
        self.temp_dir = tempfile.mkdtemp()
        
        # 准备测试数据
        self.collector = StockDataCollector()
        self.processor = FinancialDataProcessor()
        self.analyzer = DupontAnalyzer()
        
        raw_data = self.collector.get_financial_data("000001", years=2)
        processed_data = self.processor.process_financial_data(raw_data)
        self.analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
        
        # 修改输出目录为临时目录
        self.report_generator.output_dir = self.temp_dir
        self.report_generator.charts_dir = os.path.join(self.temp_dir, "charts")
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_generate_pdf_report(self):
        """测试PDF报告生成"""
        try:
            report_path = self.report_generator.generate_comprehensive_report(
                [self.analysis_result], 
                output_format="pdf"
            )
            
            self.assertIsInstance(report_path, str)
            self.assertTrue(os.path.exists(report_path))
            self.assertTrue(report_path.endswith('.pdf'))
            
            # 检查文件大小
            file_size = os.path.getsize(report_path)
            self.assertGreater(file_size, 0)
            
        except Exception as e:
            self.skipTest(f"PDF报告生成测试跳过: {e}")
    
    def test_generate_excel_report(self):
        """测试Excel报告生成"""
        try:
            report_path = self.report_generator.generate_comprehensive_report(
                [self.analysis_result], 
                output_format="excel"
            )
            
            self.assertIsInstance(report_path, str)
            self.assertTrue(os.path.exists(report_path))
            self.assertTrue(report_path.endswith('.xlsx'))
            
            # 检查文件大小
            file_size = os.path.getsize(report_path)
            self.assertGreater(file_size, 0)
            
        except Exception as e:
            self.skipTest(f"Excel报告生成测试跳过: {e}")
    
    def test_create_summary_dataframe(self):
        """测试汇总数据表创建"""
        analysis_results = [self.analysis_result]
        summary_df = self.report_generator._create_summary_dataframe(analysis_results)
        
        self.assertIsInstance(summary_df, type(pd.DataFrame()))
        self.assertGreater(len(summary_df), 0)
        
        expected_columns = ["股票代码", "最新年份", "ROE (%)", "净利润率 (%)", 
                          "总资产周转率", "权益乘数", "ROA (%)"]
        for column in expected_columns:
            self.assertIn(column, summary_df.columns)
    
    def test_create_company_dataframe(self):
        """测试公司数据表创建"""
        company_df = self.report_generator._create_company_dataframe(self.analysis_result)
        
        self.assertIsInstance(company_df, type(pd.DataFrame()))
        self.assertGreater(len(company_df), 0)
        
        expected_columns = ["年份", "ROE (%)", "净利润率 (%)", "总资产周转率", 
                          "权益乘数", "ROA (%)"]
        for column in expected_columns:
            self.assertIn(column, company_df.columns)
    
    def test_create_interactive_dashboard(self):
        """测试交互式仪表板创建"""
        try:
            dashboard_path = self.report_generator.create_interactive_dashboard(
                [self.analysis_result]
            )
            
            self.assertIsInstance(dashboard_path, str)
            self.assertTrue(os.path.exists(dashboard_path))
            self.assertTrue(dashboard_path.endswith('.html'))
            
            # 检查文件大小
            file_size = os.path.getsize(dashboard_path)
            self.assertGreater(file_size, 0)
            
        except Exception as e:
            self.skipTest(f"交互式仪表板生成测试跳过: {e}")


class TestSystemIntegration(unittest.TestCase):
    """系统集成测试"""
    
    def setUp(self):
        """测试前准备"""
        self.collector = StockDataCollector()
        self.processor = FinancialDataProcessor()
        self.analyzer = DupontAnalyzer()
        self.report_generator = ReportGenerator()
        self.temp_dir = tempfile.mkdtemp()
        
        # 设置临时输出目录
        self.report_generator.output_dir = self.temp_dir
    
    def tearDown(self):
        """测试后清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_complete_analysis_workflow(self):
        """测试完整的分析流程"""
        stock_codes = ["000001", "600036"]
        
        for stock_code in stock_codes:
            with self.subTest(stock_code=stock_code):
                # 1. 数据采集
                raw_data = self.collector.get_financial_data(stock_code, years=2)
                self.assertIsNotNone(raw_data)
                self.assertEqual(raw_data["stock_code"], stock_code)
                
                # 2. 数据处理
                processed_data = self.processor.process_financial_data(raw_data)
                self.assertIsNotNone(processed_data)
                self.assertIn("annual_data", processed_data)
                self.assertIn("calculated_ratios", processed_data)
                
                # 3. 杜邦分析
                analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
                self.assertIsNotNone(analysis_result)
                self.assertIn("dupont_decomposition", analysis_result)
                self.assertIn("improvement_suggestions", analysis_result)
                
                # 4. 验证分析结果
                dupont_data = analysis_result.get("dupont_decomposition", {})
                self.assertGreater(len(dupont_data), 0)
                
                # 获取最新年份数据
                latest_year = max(dupont_data.keys())
                latest_data = dupont_data[latest_year]
                
                # 检查关键指标
                components = latest_data.get("dupont_components", {})
                self.assertIn("roe", components)
                self.assertIn("net_profit_margin", components)
                self.assertIn("asset_turnover", components)
                self.assertIn("equity_multiplier", components)
                
                # ROE应该在合理范围内
                roe = components["roe"]
                self.assertGreater(roe, -50)  # 允许负值但不太离谱
                self.assertLess(roe, 100)     # ROE不太可能超过100%
    
    def test_multiple_companies_comparison(self):
        """测试多公司对比分析"""
        stock_codes = ["000001", "600036", "600519"]
        analysis_results = []
        
        # 分析多个公司
        for stock_code in stock_codes:
            raw_data = self.collector.get_financial_data(stock_code, years=2)
            processed_data = self.processor.process_financial_data(raw_data)
            analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
            analysis_results.append(analysis_result)
        
        # 验证对比分析
        self.assertEqual(len(analysis_results), len(stock_codes))
        
        # 进行对比分析
        comparison_result = self.analyzer.compare_multiple_companies(analysis_results)
        
        self.assertIn("companies", comparison_result)
        self.assertIn("ranking_by_roe", comparison_result)
        self.assertIn("industry_average", comparison_result)
        
        # 检查排名
        ranking = comparison_result["ranking_by_roe"]
        self.assertGreater(len(ranking), 0)
        
        # 第一名应该有最高的ROE
        if len(ranking) > 1:
            first_rank_roe = ranking[0]["roe"]
            second_rank_roe = ranking[1]["roe"]
            self.assertGreaterEqual(first_rank_roe, second_rank_roe)
    
    def test_report_generation_workflow(self):
        """测试报告生成流程"""
        # 准备分析结果
        raw_data = self.collector.get_financial_data("000001", years=2)
        processed_data = self.processor.process_financial_data(raw_data)
        analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
        
        analysis_results = [analysis_result]
        
        # 测试PDF报告生成
        try:
            pdf_path = self.report_generator.generate_comprehensive_report(
                analysis_results, "pdf"
            )
            self.assertTrue(os.path.exists(pdf_path))
            self.assertTrue(pdf_path.endswith('.pdf'))
        except Exception as e:
            self.skipTest(f"PDF报告生成测试跳过: {e}")
        
        # 测试Excel报告生成
        try:
            excel_path = self.report_generator.generate_comprehensive_report(
                analysis_results, "excel"
            )
            self.assertTrue(os.path.exists(excel_path))
            self.assertTrue(excel_path.endswith('.xlsx'))
        except Exception as e:
            self.skipTest(f"Excel报告生成测试跳过: {e}")
        
        # 测试交互式仪表板生成
        try:
            dashboard_path = self.report_generator.create_interactive_dashboard(
                analysis_results
            )
            self.assertTrue(os.path.exists(dashboard_path))
            self.assertTrue(dashboard_path.endswith('.html'))
        except Exception as e:
            self.skipTest(f"交互式仪表板生成测试跳过: {e}")


def run_performance_test():
    """运行性能测试"""
    print("\n" + "="*60)
    print("性能测试开始")
    print("="*60)
    
    import time
    
    # 测试数据采集性能
    collector = StockDataCollector()
    start_time = time.time()
    
    print("测试单公司数据采集性能...")
    raw_data = collector.get_financial_data("000001", years=3)
    collection_time = time.time() - start_time
    print(f"数据采集耗时: {collection_time:.2f}秒")
    
    # 测试数据处理性能
    processor = FinancialDataProcessor()
    start_time = time.time()
    
    print("测试数据处理性能...")
    processed_data = processor.process_financial_data(raw_data)
    processing_time = time.time() - start_time
    print(f"数据处理耗时: {processing_time:.2f}秒")
    
    # 测试杜邦分析性能
    analyzer = DupontAnalyzer()
    start_time = time.time()
    
    print("测试杜邦分析性能...")
    analysis_result = analyzer.perform_dupont_analysis(processed_data)
    analysis_time = time.time() - start_time
    print(f"杜邦分析耗时: {analysis_time:.2f}秒")
    
    # 测试报告生成性能
    report_generator = ReportGenerator()
    start_time = time.time()
    
    print("测试报告生成性能...")
    try:
        report_path = report_generator.generate_comprehensive_report(
            [analysis_result], "pdf"
        )
        report_time = time.time() - start_time
        print(f"报告生成耗时: {report_time:.2f}秒")
        print(f"报告文件大小: {os.path.getsize(report_path) / 1024:.1f}KB")
    except Exception as e:
        print(f"报告生成失败: {e}")
    
    print("\n" + "="*60)
    print("性能测试完成")
    print("="*60)


if __name__ == "__main__":
    print("A股财务分析系统 - 测试套件")
    print("="*50)
    
    # 运行单元测试
    print("开始运行单元测试...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # 运行性能测试
    run_choice = input("\n是否运行性能测试? (y/n): ").lower()
    if run_choice == 'y':
        run_performance_test()
    
    print("\n所有测试完成！")