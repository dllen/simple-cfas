#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
杜邦分析核心算法模块
实现杜邦分析三因素分解和相关计算
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
from config import DUPONT_ANALYSIS

logger = logging.getLogger(__name__)


class DupontAnalyzer:
    """杜邦分析器"""
    
    def __init__(self):
        self.analysis_results = {}
    
    def perform_dupont_analysis(self, processed_data: Dict) -> Dict:
        """执行杜邦分析"""
        if not processed_data:
            return {}
        
        stock_code = processed_data.get("stock_code", "")
        logger.info(f"开始杜邦分析: {stock_code}")
        
        analysis_result = {
            "stock_code": stock_code,
            "analysis_date": datetime.now().isoformat(),
            "dupont_decomposition": {},
            "trend_analysis": {},
            "component_analysis": {},
            "improvement_suggestions": []
        }
        
        # 获取年度数据
        annual_data = processed_data.get("annual_data", {})
        if not annual_data:
            logger.warning(f"缺少年度数据，无法进行杜邦分析: {stock_code}")
            return analysis_result
        
        # 执行杜邦三因素分解
        analysis_result["dupont_decomposition"] = self._calculate_dupont_decomposition(annual_data)
        
        # 趋势分析
        analysis_result["trend_analysis"] = self._analyze_trends(analysis_result["dupont_decomposition"])
        
        # 成分分析
        analysis_result["component_analysis"] = self._analyze_components(analysis_result["dupont_decomposition"])
        
        # 生成改进建议
        analysis_result["improvement_suggestions"] = self._generate_suggestions(analysis_result)
        
        logger.info(f"杜邦分析完成: {stock_code}")
        return analysis_result
    
    def _calculate_dupont_decomposition(self, annual_data: Dict) -> Dict:
        """计算杜邦三因素分解"""
        decomposition = {}
        
        # 按年份计算杜邦分析
        years = sorted(annual_data.keys())
        
        for year in years:
            report = annual_data[year]
            
            # 获取财务数据
            income_statement = report.get("income_statement", {})
            balance_sheet = report.get("balance_sheet", {})
            
            operating_revenue = income_statement.get("operating_revenue", 0)
            net_profit = income_statement.get("net_profit", 0)
            total_assets = balance_sheet.get("total_assets", 0)
            shareholders_equity = balance_sheet.get("shareholders_equity", 0)
            
            # 杜邦三因素计算
            # 1. 净利润率 = 净利润 / 营业收入
            net_profit_margin = (net_profit / operating_revenue * 100) if operating_revenue > 0 else 0
            
            # 2. 总资产周转率 = 营业收入 / 总资产
            asset_turnover = (operating_revenue / total_assets) if total_assets > 0 else 0
            
            # 3. 权益乘数 = 总资产 / 股东权益
            equity_multiplier = (total_assets / shareholders_equity) if shareholders_equity > 0 else 0
            
            # 4. 净资产收益率(ROE) = 净利润率 × 总资产周转率 × 权益乘数
            roe = net_profit_margin * asset_turnover * equity_multiplier
            
            # 5. 总资产收益率(ROA) = 净利润 / 总资产
            roa = (net_profit / total_assets * 100) if total_assets > 0 else 0
            
            decomposition[year] = {
                "year": year,
                "original_data": {
                    "operating_revenue": operating_revenue,
                    "net_profit": net_profit,
                    "total_assets": total_assets,
                    "shareholders_equity": shareholders_equity
                },
                "dupont_components": {
                    "net_profit_margin": net_profit_margin,        # 净利润率 (%)
                    "asset_turnover": asset_turnover,             # 总资产周转率
                    "equity_multiplier": equity_multiplier,       # 权益乘数
                    "roe": roe,                                     # 净资产收益率 (%)
                    "roa": roa                                      # 总资产收益率 (%)
                },
                "validation": {
                    "dupont_equation_check": self._validate_dupont_equation(net_profit_margin, asset_turnover, equity_multiplier, roe),
                    "data_quality_score": self._assess_data_quality_for_year(report)
                }
            }
        
        return decomposition
    
    def _validate_dupont_equation(self, net_margin: float, asset_turnover: float, equity_multiplier: float, roe: float) -> Dict:
        """验证杜邦方程的正确性"""
        # ROE = 净利润率 × 总资产周转率 × 权益乘数
        calculated_roe = net_margin * asset_turnover * equity_multiplier
        
        # 允许1%的误差
        tolerance = 1.0
        difference = abs(roe - calculated_roe)
        is_valid = difference <= tolerance
        
        return {
            "is_valid": is_valid,
            "reported_roe": roe,
            "calculated_roe": calculated_roe,
            "difference": difference,
            "tolerance": tolerance
        }
    
    def _assess_data_quality_for_year(self, report: Dict) -> float:
        """评估单年数据质量"""
        completeness = report.get("data_completeness", {}).get("overall_completeness", 0)
        return completeness
    
    def _analyze_trends(self, decomposition: Dict) -> Dict:
        """分析趋势"""
        if not decomposition:
            return {}
        
        trend_analysis = {
            "roe_trend": {},
            "component_trends": {},
            "overall_assessment": ""
        }
        
        # 提取各年份数据
        years = sorted(decomposition.keys())
        roe_values = [decomposition[year]["dupont_components"]["roe"] for year in years]
        net_margin_values = [decomposition[year]["dupont_components"]["net_profit_margin"] for year in years]
        asset_turnover_values = [decomposition[year]["dupont_components"]["asset_turnover"] for year in years]
        equity_multiplier_values = [decomposition[year]["dupont_components"]["equity_multiplier"] for year in years]
        
        # ROE趋势分析
        trend_analysis["roe_trend"] = {
            "years": years,
            "values": roe_values,
            "trend_direction": self._determine_trend_direction(roe_values),
            "average_roe": np.mean(roe_values),
            "roe_volatility": np.std(roe_values)
        }
        
        # 各成分趋势分析
        trend_analysis["component_trends"] = {
            "net_profit_margin": {
                "years": years,
                "values": net_margin_values,
                "trend_direction": self._determine_trend_direction(net_margin_values),
                "average_value": np.mean(net_margin_values)
            },
            "asset_turnover": {
                "years": years,
                "values": asset_turnover_values,
                "trend_direction": self._determine_trend_direction(asset_turnover_values),
                "average_value": np.mean(asset_turnover_values)
            },
            "equity_multiplier": {
                "years": years,
                "values": equity_multiplier_values,
                "trend_direction": self._determine_trend_direction(equity_multiplier_values),
                "average_value": np.mean(equity_multiplier_values)
            }
        }
        
        # 总体评估
        trend_analysis["overall_assessment"] = self._assess_overall_trend(trend_analysis)
        
        return trend_analysis
    
    def _determine_trend_direction(self, values: List[float]) -> str:
        """确定趋势方向"""
        if len(values) < 2:
            return "insufficient_data"
        
        # 简单线性回归确定趋势
        x = np.arange(len(values))
        slope, _ = np.polyfit(x, values, 1)
        
        if slope > 0.1:
            return "increasing"
        elif slope < -0.1:
            return "decreasing"
        else:
            return "stable"
    
    def _assess_overall_trend(self, trend_analysis: Dict) -> str:
        """评估总体趋势"""
        roe_trend = trend_analysis["roe_trend"]["trend_direction"]
        
        if roe_trend == "increasing":
            return "ROE呈上升趋势，公司盈利能力在改善"
        elif roe_trend == "decreasing":
            return "ROE呈下降趋势，需要关注盈利能力变化"
        else:
            return "ROE相对稳定，盈利能力保持平稳"
    
    def _analyze_components(self, decomposition: Dict) -> Dict:
        """分析各成分贡献"""
        if not decomposition:
            return {}
        
        component_analysis = {
            "profitability_analysis": {},
            "efficiency_analysis": {},
            "leverage_analysis": {},
            "contribution_analysis": {}
        }
        
        # 获取最新年份数据进行分析
        latest_year = max(decomposition.keys())
        latest_data = decomposition[latest_year]["dupont_components"]
        
        # 盈利能力分析
        component_analysis["profitability_analysis"] = self._analyze_profitability(latest_data["net_profit_margin"])
        
        # 运营效率分析
        component_analysis["efficiency_analysis"] = self._analyze_efficiency(latest_data["asset_turnover"])
        
        # 财务杠杆分析
        component_analysis["leverage_analysis"] = self._analyze_leverage(latest_data["equity_multiplier"])
        
        # 贡献度分析
        component_analysis["contribution_analysis"] = self._calculate_contribution(decomposition)
        
        return component_analysis
    
    def _analyze_profitability(self, net_margin: float) -> Dict:
        """分析盈利能力"""
        if net_margin >= 15:
            level = "优秀"
            description = "净利润率超过15%，盈利能力很强"
        elif net_margin >= 10:
            level = "良好"
            description = "净利润率在10%-15%之间，盈利能力较好"
        elif net_margin >= 5:
            level = "一般"
            description = "净利润率在5%-10%之间，盈利能力一般"
        else:
            level = "较差"
            description = "净利润率低于5%，盈利能力较弱"
        
        return {
            "net_profit_margin": net_margin,
            "profitability_level": level,
            "description": description,
            "industry_benchmark": "行业平均水平约8-12%"
        }
    
    def _analyze_efficiency(self, asset_turnover: float) -> Dict:
        """分析运营效率"""
        if asset_turnover >= 1.0:
            level = "优秀"
            description = "总资产周转率超过1.0，资产使用效率很高"
        elif asset_turnover >= 0.7:
            level = "良好"
            description = "总资产周转率在0.7-1.0之间，资产使用效率较好"
        elif asset_turnover >= 0.4:
            level = "一般"
            description = "总资产周转率在0.4-0.7之间，资产使用效率一般"
        else:
            level = "较差"
            description = "总资产周转率低于0.4，资产使用效率较低"
        
        return {
            "asset_turnover": asset_turnover,
            "efficiency_level": level,
            "description": description,
            "industry_benchmark": "行业平均水平约0.5-0.8"
        }
    
    def _analyze_leverage(self, equity_multiplier: float) -> Dict:
        """分析财务杠杆"""
        if equity_multiplier >= 3.0:
            level = "高杠杆"
            description = "权益乘数超过3.0，财务杠杆较高，风险较大"
        elif equity_multiplier >= 2.0:
            level = "中等杠杆"
            description = "权益乘数在2.0-3.0之间，财务杠杆适中"
        elif equity_multiplier >= 1.5:
            level = "低杠杆"
            description = "权益乘数在1.5-2.0之间，财务杠杆较低"
        else:
            level = "极低杠杆"
            description = "权益乘数低于1.5，财务杠杆很低"
        
        return {
            "equity_multiplier": equity_multiplier,
            "leverage_level": level,
            "description": description,
            "risk_assessment": "需要关注偿债能力" if equity_multiplier >= 3.0 else "财务风险可控",
            "industry_benchmark": "行业平均水平约1.8-2.5"
        }
    
    def _calculate_contribution(self, decomposition: Dict) -> Dict:
        """计算各因素对ROE的贡献度"""
        if len(decomposition) < 2:
            return {"message": "数据不足，无法计算贡献度分析"}
        
        # 获取最近两年数据
        years = sorted(decomposition.keys())
        current_year = years[-1]
        previous_year = years[-2]
        
        current_data = decomposition[current_year]["dupont_components"]
        previous_data = decomposition[previous_year]["dupont_components"]
        
        # 计算ROE变化
        roe_change = current_data["roe"] - previous_data["roe"]
        
        # 计算各成分变化
        margin_change = current_data["net_profit_margin"] - previous_data["net_profit_margin"]
        turnover_change = current_data["asset_turnover"] - previous_data["asset_turnover"]
        multiplier_change = current_data["equity_multiplier"] - previous_data["equity_multiplier"]
        
        # 计算贡献度（简化计算）
        margin_contribution = margin_change * previous_data["asset_turnover"] * previous_data["equity_multiplier"]
        turnover_contribution = previous_data["net_profit_margin"] * turnover_change * previous_data["equity_multiplier"]
        multiplier_contribution = previous_data["net_profit_margin"] * previous_data["asset_turnover"] * multiplier_change
        
        return {
            "period": f"{previous_year} to {current_year}",
            "roe_change": roe_change,
            "component_changes": {
                "net_profit_margin": margin_change,
                "asset_turnover": turnover_change,
                "equity_multiplier": multiplier_change
            },
            "contribution_analysis": {
                "profitability_contribution": margin_contribution,
                "efficiency_contribution": turnover_contribution,
                "leverage_contribution": multiplier_contribution
            }
        }
    
    def _generate_suggestions(self, analysis_result: Dict) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        # 基于各成分分析生成建议
        component_analysis = analysis_result.get("component_analysis", {})
        
        # 盈利能力建议
        profitability = component_analysis.get("profitability_analysis", {})
        if profitability.get("profitability_level") in ["一般", "较差"]:
            suggestions.extend([
                "建议优化产品结构，提高高毛利产品占比",
                "加强成本控制，降低营业成本率",
                "提升运营效率，控制期间费用增长"
            ])
        
        # 运营效率建议
        efficiency = component_analysis.get("efficiency_analysis", {})
        if efficiency.get("efficiency_level") in ["一般", "较差"]:
            suggestions.extend([
                "优化资产配置，提高资产使用效率",
                "加强存货管理，缩短存货周转天数",
                "改善应收账款管理，提高回款速度"
            ])
        
        # 财务杠杆建议
        leverage = component_analysis.get("leverage_analysis", {})
        if leverage.get("leverage_level") == "高杠杆":
            suggestions.extend([
                "关注财务风险，适当降低负债水平",
                "优化资本结构，平衡债务与权益比例",
                "提高偿债能力，确保财务安全"
            ])
        
        # 趋势建议
        trend_analysis = analysis_result.get("trend_analysis", {})
        if trend_analysis.get("roe_trend", {}).get("trend_direction") == "decreasing":
            suggestions.append("ROE呈下降趋势，建议深入分析盈利能力变化原因")
        
        if not suggestions:
            suggestions.append("公司整体财务状况良好，建议继续保持现有经营策略")
        
        return suggestions
    
    def create_dupont_analysis_table(self, analysis_result: Dict) -> pd.DataFrame:
        """创建杜邦分析结果表"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        
        if not dupont_data:
            return pd.DataFrame()
        
        table_data = []
        for year, data in dupont_data.items():
            components = data.get("dupont_components", {})
            
            row = {
                "年份": year,
                "ROE(%)": round(components.get("roe", 0), 2),
                "净利润率(%)": round(components.get("net_profit_margin", 0), 2),
                "总资产周转率": round(components.get("asset_turnover", 0), 3),
                "权益乘数": round(components.get("equity_multiplier", 0), 2),
                "ROA(%)": round(components.get("roa", 0), 2),
                "数据质量": "✓" if data.get("validation", {}).get("dupont_equation_check", {}).get("is_valid", False) else "✗"
            }
            
            table_data.append(row)
        
        return pd.DataFrame(table_data)
    
    def compare_multiple_companies(self, analysis_results: List[Dict]) -> Dict:
        """对比多家公司的杜邦分析结果"""
        if not analysis_results:
            return {}
        
        comparison_result = {
            "companies": [],
            "latest_year_comparison": {},
            "ranking_by_roe": [],
            "industry_average": {},
            "best_performers": {},
            "analysis_summary": ""
        }
        
        # 提取各公司最新年份数据
        company_data = []
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                latest_data = dupont_data[latest_year]
                components = latest_data.get("dupont_components", {})
                
                company_info = {
                    "stock_code": stock_code,
                    "year": latest_year,
                    "roe": components.get("roe", 0),
                    "net_profit_margin": components.get("net_profit_margin", 0),
                    "asset_turnover": components.get("asset_turnover", 0),
                    "equity_multiplier": components.get("equity_multiplier", 0)
                }
                
                company_data.append(company_info)
                comparison_result["companies"].append(stock_code)
        
        # 按ROE排序
        company_data.sort(key=lambda x: x["roe"], reverse=True)
        comparison_result["ranking_by_roe"] = [
            {"rank": i+1, "stock_code": data["stock_code"], "roe": data["roe"]}
            for i, data in enumerate(company_data)
        ]
        
        # 计算行业平均值
        if company_data:
            df = pd.DataFrame(company_data)
            comparison_result["industry_average"] = {
                "average_roe": df["roe"].mean(),
                "average_net_profit_margin": df["net_profit_margin"].mean(),
                "average_asset_turnover": df["asset_turnover"].mean(),
                "average_equity_multiplier": df["equity_multiplier"].mean()
            }
        
        # 识别表现最佳的公司
        if company_data:
            best_roe = company_data[0]
            comparison_result["best_performers"] = {
                "highest_roe": {
                    "stock_code": best_roe["stock_code"],
                    "roe": best_roe["roe"]
                }
            }
        
        return comparison_result


if __name__ == "__main__":
    # 测试杜邦分析功能
    from data_collector import StockDataCollector
    from financial_processor import FinancialDataProcessor
    
    # 采集和处理数据
    collector = StockDataCollector()
    processor = FinancialDataProcessor()
    analyzer = DupontAnalyzer()
    
    stock_code = "000001"
    raw_data = collector.get_financial_data(stock_code, years=3)
    processed_data = processor.process_financial_data(raw_data)
    
    # 执行杜邦分析
    analysis_result = analyzer.perform_dupont_analysis(processed_data)
    
    # 显示分析结果
    print(f"=== 杜邦分析结果: {stock_code} ===")
    
    # 创建分析表格
    analysis_table = analyzer.create_dupont_analysis_table(analysis_result)
    print("\n杜邦分析表:")
    print(analysis_table.to_string(index=False))
    
    # 显示趋势分析
    trend_analysis = analysis_result.get("trend_analysis", {})
    print(f"\nROE趋势: {trend_analysis.get('overall_assessment', '')}")
    
    # 显示成分分析
    component_analysis = analysis_result.get("component_analysis", {})
    profitability = component_analysis.get("profitability_analysis", {})
    efficiency = component_analysis.get("efficiency_analysis", {})
    leverage = component_analysis.get("leverage_analysis", {})
    
    print(f"\n盈利能力: {profitability.get('profitability_level', '')} - {profitability.get('description', '')}")
    print(f"运营效率: {efficiency.get('efficiency_level', '')} - {efficiency.get('description', '')}")
    print(f"财务杠杆: {leverage.get('leverage_level', '')} - {leverage.get('description', '')}")
    
    # 显示改进建议
    suggestions = analysis_result.get("improvement_suggestions", [])
    print(f"\n改进建议:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"{i}. {suggestion}")