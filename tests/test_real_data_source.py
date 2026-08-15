#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""真实数据源适配器测试（使用注入的假 akshare 模块，无需网络）"""

import os
import sys
import unittest

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from real_data_source import AkshareAdapter, _to_float


class FakeAkshareAbstract:
    """仅提供财务摘要的假 akshare"""

    def stock_financial_abstract(self, symbol):
        # 结构与真实 akshare.stock_financial_abstract 一致：
        # 无资产总计字段，总资产需通过 股东权益 × 权益乘数 反推
        return pd.DataFrame(
            {
                "选项": ["基本面", "基本面", "基本面", "基本面"],
                "指标": ["营业总收入", "净利润", "股东权益合计(净资产)", "权益乘数"],
                "20221231": ["100,000,000", "10,000,000", "80,000,000", "2.5"],
                "20231231": ["120000000", "12000000", "96000000", "2.5"],
            }
        )


class FakeAkshareIndicators:
    """仅提供财务分析指标的假 akshare"""

    def stock_financial_abstract(self, symbol):
        raise RuntimeError("abstract unavailable")

    def stock_financial_analysis_indicator(self, symbol, start_year):
        return pd.DataFrame(
            {
                "日期": ["2023-03-31", "2023-12-31"],
                "销售净利率(%)": [9.0, 10.0],
                "净资产收益率(%)": [3.0, 12.5],
                "总资产周转率(次)": [0.1, 0.5],
                "权益乘数": [2.5, 2.5],
            }
        )


class BrokenAkshare:
    def stock_financial_abstract(self, symbol):
        raise RuntimeError("network down")

    def stock_financial_analysis_indicator(self, symbol, start_year):
        raise RuntimeError("network down")


class TestToFloat(unittest.TestCase):
    def test_parses_commas_and_rejects_junk(self):
        self.assertEqual(_to_float("1,000.5"), 1000.5)
        self.assertIsNone(_to_float("--"))
        self.assertIsNone(_to_float(""))
        self.assertIsNone(_to_float(None))


class TestAbstractPath(unittest.TestCase):
    def test_builds_report_from_abstract(self):
        adapter = AkshareAdapter(ak_module=FakeAkshareAbstract())
        report = adapter.fetch_annual_report("600519", 2023)
        self.assertIsNotNone(report)
        self.assertEqual(report["income_statement"]["operating_revenue"], 120000000.0)
        self.assertEqual(report["income_statement"]["net_profit"], 12000000.0)
        self.assertAlmostEqual(report["balance_sheet"]["total_assets"], 96000000.0 * 2.5)
        self.assertEqual(report["balance_sheet"]["shareholders_equity"], 96000000.0)
        self.assertEqual(report["data_source"], "akshare")

    def test_missing_year_returns_none(self):
        adapter = AkshareAdapter(ak_module=FakeAkshareAbstract())
        self.assertIsNone(adapter.fetch_annual_report("600519", 2019))


class TestIndicatorPath(unittest.TestCase):
    def test_derives_consistent_figures_from_ratios(self):
        adapter = AkshareAdapter(ak_module=FakeAkshareIndicators())
        report = adapter.fetch_annual_report("600519", 2023)
        self.assertIsNotNone(report)
        income = report["income_statement"]
        balance = report["balance_sheet"]
        # 反推的绝对值必须严格还原真实比率
        self.assertAlmostEqual(income["net_profit"] / income["operating_revenue"] * 100, 10.0)
        self.assertAlmostEqual(income["operating_revenue"] / balance["total_assets"], 0.5)
        self.assertAlmostEqual(balance["total_assets"] / balance["shareholders_equity"], 2.5)
        self.assertEqual(report["data_source"], "akshare_indicators")


class TestFailures(unittest.TestCase):
    def test_broken_akshare_returns_none(self):
        adapter = AkshareAdapter(ak_module=BrokenAkshare())
        self.assertIsNone(adapter.fetch_annual_report("600519", 2023))

    def test_env_kill_switch(self):
        adapter = AkshareAdapter(ak_module=FakeAkshareAbstract())
        os.environ["DUPONT_REAL_DATA"] = "0"
        try:
            self.assertFalse(adapter.available())
            self.assertIsNone(adapter.fetch_annual_report("600519", 2023))
        finally:
            del os.environ["DUPONT_REAL_DATA"]


if __name__ == "__main__":
    unittest.main()
