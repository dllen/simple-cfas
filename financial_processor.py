#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
财务数据处理器
负责解析和处理采集到的财务数据，为杜邦分析做准备
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
from config import FINANCIAL_INDICATORS

logger = logging.getLogger(__name__)


class FinancialDataProcessor:
    """财务数据处理器"""
    
    def __init__(self):
        self.processed_data = {}
    
    def process_financial_data(self, raw_data: Dict) -> Dict:
        """处理原始财务数据"""
        if not raw_data:
            return {}
        
        stock_code = raw_data.get("stock_code", "")
        logger.info(f"开始处理财务数据: {stock_code}")
        
        processed_data = {
            "stock_code": stock_code,
            "processed_time": datetime.now().isoformat(),
            "annual_data": {},
            "quarterly_data": {},
            "calculated_ratios": {},
            "data_quality": {}
        }
        
        # 处理年度数据
        if "annual_reports" in raw_data:
            processed_data["annual_data"] = self._process_annual_reports(raw_data["annual_reports"])
        
        # 处理季度数据
        if "quarterly_reports" in raw_data:
            processed_data["quarterly_data"] = self._process_quarterly_reports(raw_data["quarterly_reports"])
        
        # 计算财务比率
        if processed_data["annual_data"]:
            processed_data["calculated_ratios"] = self._calculate_financial_ratios(processed_data["annual_data"])
        
        # 评估数据质量
        processed_data["data_quality"] = self._assess_data_quality(processed_data)
        
        logger.info(f"财务数据处理完成: {stock_code}")
        return processed_data
    
    def _process_annual_reports(self, annual_reports: Dict) -> Dict:
        """处理年度报告"""
        processed_annual = {}
        
        for year, report in annual_reports.items():
            try:
                # 提取三大报表数据
                income_statement = report.get("income_statement", {})
                balance_sheet = report.get("balance_sheet", {})
                cash_flow = report.get("cash_flow", {})
                key_ratios = report.get("key_ratios", {})
                
                # 标准化财务数据
                processed_report = {
                    "year": int(year),
                    "income_statement": self._standardize_income_statement(income_statement),
                    "balance_sheet": self._standardize_balance_sheet(balance_sheet),
                    "cash_flow": self._standardize_cash_flow(cash_flow),
                    "key_ratios": self._standardize_key_ratios(key_ratios)
                }
                
                # 验证数据完整性
                processed_report["data_completeness"] = self._check_data_completeness(processed_report)
                
                processed_annual[year] = processed_report
                
            except Exception as e:
                logger.error(f"处理年报数据失败 {year}: {e}")
                continue
        
        return processed_annual
    
    def _process_quarterly_reports(self, quarterly_reports: Dict) -> Dict:
        """处理季度报告"""
        processed_quarterly = {}
        
        for quarter_key, report in quarterly_reports.items():
            try:
                # 提取关键财务数据
                income_statement = report.get("income_statement", {})
                balance_sheet = report.get("balance_sheet", {})
                
                # 标准化季度数据
                processed_report = {
                    "quarter_key": quarter_key,
                    "income_statement": self._standardize_income_statement(income_statement, is_quarterly=True),
                    "balance_sheet": self._standardize_balance_sheet(balance_sheet)
                }
                
                processed_quarterly[quarter_key] = processed_report
                
            except Exception as e:
                logger.error(f"处理季报数据失败 {quarter_key}: {e}")
                continue
        
        return processed_quarterly
    
    def _standardize_income_statement(self, income_data: Dict, is_quarterly: bool = False) -> Dict:
        """标准化利润表数据"""
        standardized = {
            "operating_revenue": income_data.get("operating_revenue", 0),
            "operating_cost": income_data.get("operating_cost", 0),
            "gross_profit": income_data.get("gross_profit", 0),
            "operating_expenses": income_data.get("operating_expenses", 0),
            "operating_profit": income_data.get("operating_profit", 0),
            "net_profit": income_data.get("net_profit", 0),
            "eps": income_data.get("eps", 0)
        }
        
        # 计算缺失的关键指标
        if standardized["gross_profit"] == 0 and standardized["operating_revenue"] > 0:
            standardized["gross_profit"] = standardized["operating_revenue"] - standardized["operating_cost"]
        
        if standardized["operating_profit"] == 0:
            standardized["operating_profit"] = standardized["gross_profit"] - standardized["operating_expenses"]
        
        return standardized
    
    def _standardize_balance_sheet(self, balance_data: Dict) -> Dict:
        """标准化资产负债表数据"""
        standardized = {
            "total_assets": balance_data.get("total_assets", 0),
            "total_liabilities": balance_data.get("total_liabilities", 0),
            "shareholders_equity": balance_data.get("shareholders_equity", 0),
            "current_assets": balance_data.get("current_assets", 0),
            "current_liabilities": balance_data.get("current_liabilities", 0),
            "inventory": balance_data.get("inventory", 0),
            "accounts_receivable": balance_data.get("accounts_receivable", 0),
            "cash_and_equivalents": balance_data.get("cash_and_equivalents", 0)
        }
        
        # 验证会计恒等式：资产 = 负债 + 所有者权益
        if (standardized["total_assets"] == 0 and 
            standardized["total_liabilities"] > 0 and 
            standardized["shareholders_equity"] > 0):
            standardized["total_assets"] = standardized["total_liabilities"] + standardized["shareholders_equity"]
        
        return standardized
    
    def _standardize_cash_flow(self, cash_flow_data: Dict) -> Dict:
        """标准化现金流量表数据"""
        standardized = {
            "operating_cash_flow": cash_flow_data.get("operating_cash_flow", 0),
            "investing_cash_flow": cash_flow_data.get("investing_cash_flow", 0),
            "financing_cash_flow": cash_flow_data.get("financing_cash_flow", 0),
            "net_cash_flow": cash_flow_data.get("net_cash_flow", 0)
        }
        
        # 验证现金流量平衡
        if (standardized["net_cash_flow"] == 0 and 
            standardized["operating_cash_flow"] != 0):
            standardized["net_cash_flow"] = (standardized["operating_cash_flow"] + 
                                           standardized["investing_cash_flow"] + 
                                           standardized["financing_cash_flow"])
        
        return standardized
    
    def _standardize_key_ratios(self, ratios_data: Dict) -> Dict:
        """标准化关键财务比率"""
        standardized = {
            "roe": ratios_data.get("roe", 0),
            "roa": ratios_data.get("roa", 0),
            "net_profit_margin": ratios_data.get("net_profit_margin", 0),
            "asset_turnover": ratios_data.get("asset_turnover", 0),
            "equity_multiplier": ratios_data.get("equity_multiplier", 0),
            "current_ratio": ratios_data.get("current_ratio", 0),
            "debt_to_equity": ratios_data.get("debt_to_equity", 0),
            "gross_profit_margin": ratios_data.get("gross_profit_margin", 0),
            "operating_profit_margin": ratios_data.get("operating_profit_margin", 0)
        }
        
        return standardized
    
    def _check_data_completeness(self, report: Dict) -> Dict:
        """检查数据完整性"""
        completeness = {
            "income_statement_complete": True,
            "balance_sheet_complete": True,
            "cash_flow_complete": True,
            "overall_completeness": 100
        }
        
        # 检查利润表
        income_data = report.get("income_statement", {})
        required_income_fields = ["operating_revenue", "net_profit"]
        for field in required_income_fields:
            if not income_data.get(field):
                completeness["income_statement_complete"] = False
                break
        
        # 检查资产负债表
        balance_data = report.get("balance_sheet", {})
        required_balance_fields = ["total_assets", "shareholders_equity"]
        for field in required_balance_fields:
            if not balance_data.get(field):
                completeness["balance_sheet_complete"] = False
                break
        
        # 检查现金流量表
        cash_flow_data = report.get("cash_flow", {})
        required_cash_flow_fields = ["operating_cash_flow"]
        for field in required_cash_flow_fields:
            if not cash_flow_data.get(field):
                completeness["cash_flow_complete"] = False
                break
        
        # 计算整体完整性
        complete_sections = sum([
            completeness["income_statement_complete"],
            completeness["balance_sheet_complete"],
            completeness["cash_flow_complete"]
        ])
        completeness["overall_completeness"] = (complete_sections / 3) * 100
        
        return completeness
    
    def _calculate_financial_ratios(self, annual_data: Dict) -> Dict:
        """计算财务比率"""
        calculated_ratios = {}
        
        # 按年份计算比率
        for year, report in annual_data.items():
            try:
                income_statement = report.get("income_statement", {})
                balance_sheet = report.get("balance_sheet", {})
                
                # 盈利能力比率
                profitability_ratios = self._calculate_profitability_ratios(income_statement, balance_sheet)
                
                # 运营效率比率
                efficiency_ratios = self._calculate_efficiency_ratios(income_statement, balance_sheet)
                
                # 财务杠杆比率
                leverage_ratios = self._calculate_leverage_ratios(balance_sheet)
                
                calculated_ratios[year] = {
                    "profitability": profitability_ratios,
                    "efficiency": efficiency_ratios,
                    "leverage": leverage_ratios
                }
                
            except Exception as e:
                logger.error(f"计算财务比率失败 {year}: {e}")
                continue
        
        return calculated_ratios
    
    def _calculate_profitability_ratios(self, income_statement: Dict, balance_sheet: Dict) -> Dict:
        """计算盈利能力比率"""
        operating_revenue = income_statement.get("operating_revenue", 0)
        net_profit = income_statement.get("net_profit", 0)
        gross_profit = income_statement.get("gross_profit", 0)
        shareholders_equity = balance_sheet.get("shareholders_equity", 0)
        total_assets = balance_sheet.get("total_assets", 0)
        
        ratios = {}
        
        # 净利润率
        if operating_revenue > 0:
            ratios["net_profit_margin"] = (net_profit / operating_revenue) * 100
        else:
            ratios["net_profit_margin"] = 0
        
        # 毛利率
        if operating_revenue > 0:
            ratios["gross_profit_margin"] = (gross_profit / operating_revenue) * 100
        else:
            ratios["gross_profit_margin"] = 0
        
        # 净资产收益率(ROE)
        if shareholders_equity > 0:
            ratios["roe"] = (net_profit / shareholders_equity) * 100
        else:
            ratios["roe"] = 0
        
        # 总资产收益率(ROA)
        if total_assets > 0:
            ratios["roa"] = (net_profit / total_assets) * 100
        else:
            ratios["roa"] = 0
        
        return ratios
    
    def _calculate_efficiency_ratios(self, income_statement: Dict, balance_sheet: Dict) -> Dict:
        """计算运营效率比率"""
        operating_revenue = income_statement.get("operating_revenue", 0)
        total_assets = balance_sheet.get("total_assets", 0)
        inventory = balance_sheet.get("inventory", 0)
        accounts_receivable = balance_sheet.get("accounts_receivable", 0)
        
        ratios = {}
        
        # 总资产周转率
        if total_assets > 0:
            ratios["asset_turnover"] = operating_revenue / total_assets
        else:
            ratios["asset_turnover"] = 0
        
        # 存货周转率
        if inventory > 0:
            ratios["inventory_turnover"] = operating_revenue / inventory
        else:
            ratios["inventory_turnover"] = 0
        
        # 应收账款周转率
        if accounts_receivable > 0:
            ratios["receivables_turnover"] = operating_revenue / accounts_receivable
        else:
            ratios["receivables_turnover"] = 0
        
        return ratios
    
    def _calculate_leverage_ratios(self, balance_sheet: Dict) -> Dict:
        """计算财务杠杆比率"""
        total_assets = balance_sheet.get("total_assets", 0)
        total_liabilities = balance_sheet.get("total_liabilities", 0)
        shareholders_equity = balance_sheet.get("shareholders_equity", 0)
        current_assets = balance_sheet.get("current_assets", 0)
        current_liabilities = balance_sheet.get("current_liabilities", 0)
        
        ratios = {}
        
        # 权益乘数
        if shareholders_equity > 0:
            ratios["equity_multiplier"] = total_assets / shareholders_equity
        else:
            ratios["equity_multiplier"] = 0
        
        # 负债权益比
        if shareholders_equity > 0:
            ratios["debt_to_equity"] = total_liabilities / shareholders_equity
        else:
            ratios["debt_to_equity"] = 0
        
        # 流动比率
        if current_liabilities > 0:
            ratios["current_ratio"] = current_assets / current_liabilities
        else:
            ratios["current_ratio"] = 0
        
        # 资产负债率
        if total_assets > 0:
            ratios["debt_ratio"] = (total_liabilities / total_assets) * 100
        else:
            ratios["debt_ratio"] = 0
        
        return ratios
    
    def _assess_data_quality(self, processed_data: Dict) -> Dict:
        """评估数据质量"""
        quality_assessment = {
            "overall_score": 0,
            "completeness_score": 0,
            "consistency_score": 0,
            "accuracy_score": 0,
            "issues": []
        }
        
        # 评估完整性
        annual_data = processed_data.get("annual_data", {})
        if annual_data:
            complete_reports = sum(1 for report in annual_data.values() 
                                 if report.get("data_completeness", {}).get("overall_completeness", 0) >= 80)
            quality_assessment["completeness_score"] = (complete_reports / len(annual_data)) * 100
        
        # 评估一致性（检查财务比率的一致性）
        calculated_ratios = processed_data.get("calculated_ratios", {})
        if calculated_ratios:
            consistency_issues = self._check_consistency(calculated_ratios)
            quality_assessment["consistency_score"] = max(0, 100 - len(consistency_issues) * 10)
            quality_assessment["issues"].extend(consistency_issues)
        
        # 计算总体质量分数
        quality_assessment["overall_score"] = (
            quality_assessment["completeness_score"] * 0.4 +
            quality_assessment["consistency_score"] * 0.3 +
            quality_assessment["accuracy_score"] * 0.3
        )
        
        return quality_assessment
    
    def _check_consistency(self, calculated_ratios: Dict) -> List[str]:
        """检查数据一致性"""
        issues = []
        
        # 检查ROE = 净利润率 × 总资产周转率 × 权益乘数
        for year, ratios in calculated_ratios.items():
            profitability = ratios.get("profitability", {})
            efficiency = ratios.get("efficiency", {})
            leverage = ratios.get("leverage", {})
            
            net_margin = profitability.get("net_profit_margin", 0)
            asset_turnover = efficiency.get("asset_turnover", 0)
            equity_multiplier = leverage.get("equity_multiplier", 0)
            roe = profitability.get("roe", 0)
            
            # 杜邦分析恒等式检查
            calculated_roe = net_margin * asset_turnover * equity_multiplier
            if abs(roe - calculated_roe) > 1.0:  # 允许1%的误差
                issues.append(f"{year}年ROE计算不一致: 报告ROE={roe:.2f}%, 计算ROE={calculated_roe:.2f}%")
        
        return issues
    
    def create_summary_table(self, processed_data: Dict) -> pd.DataFrame:
        """创建财务数据汇总表"""
        summary_data = []
        
        annual_data = processed_data.get("annual_data", {})
        calculated_ratios = processed_data.get("calculated_ratios", {})
        
        for year in sorted(annual_data.keys()):
            report = annual_data[year]
            ratios = calculated_ratios.get(year, {})
            
            # 基础财务数据
            income_statement = report.get("income_statement", {})
            balance_sheet = report.get("balance_sheet", {})
            
            # 关键财务比率
            profitability = ratios.get("profitability", {})
            efficiency = ratios.get("efficiency", {})
            leverage = ratios.get("leverage", {})
            
            summary_row = {
                "年份": year,
                "营业收入(万元)": income_statement.get("operating_revenue", 0) / 10000,
                "净利润(万元)": income_statement.get("net_profit", 0) / 10000,
                "总资产(万元)": balance_sheet.get("total_assets", 0) / 10000,
                "股东权益(万元)": balance_sheet.get("shareholders_equity", 0) / 10000,
                "ROE(%)": profitability.get("roe", 0),
                "ROA(%)": profitability.get("roa", 0),
                "净利润率(%)": profitability.get("net_profit_margin", 0),
                "总资产周转率": efficiency.get("asset_turnover", 0),
                "权益乘数": leverage.get("equity_multiplier", 0),
                "流动比率": leverage.get("current_ratio", 0),
                "资产负债率(%)": leverage.get("debt_ratio", 0)
            }
            
            summary_data.append(summary_row)
        
        return pd.DataFrame(summary_data)


if __name__ == "__main__":
    # 测试数据处理功能
    from data_collector import StockDataCollector
    
    # 采集测试数据
    collector = StockDataCollector()
    stock_code = "000001"
    raw_data = collector.get_financial_data(stock_code, years=2)
    
    # 处理数据
    processor = FinancialDataProcessor()
    processed_data = processor.process_financial_data(raw_data)
    
    # 显示处理结果
    print(f"股票代码: {processed_data.get('stock_code')}")
    print(f"数据质量评分: {processed_data.get('data_quality', {}).get('overall_score', 0):.1f}")
    
    # 创建汇总表
    summary_df = processor.create_summary_table(processed_data)
    print("\n财务数据汇总:")
    print(summary_df.to_string(index=False))