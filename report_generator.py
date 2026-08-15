#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化报表生成器
负责生成BI报表、图表和可视化分析
"""

import matplotlib
matplotlib.use('Agg')  # 非交互式后端：服务端/线程内生成报表必需
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
import os
from matplotlib.backends.backend_pdf import PdfPages
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.io as pio

logger = logging.getLogger(__name__)

from matplotlib.font_manager import FontProperties, findfont, fontManager

_cjk_candidates = [
    'PingFang SC',
    'Hiragino Sans GB',
    'Noto Sans CJK SC',
    'Songti SC',
    'Microsoft YaHei',
    'SimHei',
    'Arial Unicode MS',
    'STHeiti',
    'Source Han Sans SC'
]

_available = []
FONT_CN = None
for _name in _cjk_candidates:
    try:
        _path = findfont(FontProperties(family=_name), fallback_to_default=False)
        if os.path.exists(_path):
            _available.append(_name)
    except Exception:
        pass

if _available:
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = _available + ['DejaVu Sans']
    FONT_CN = FontProperties(family=_available[0])
else:
    for _p in [
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/Hiragino Sans GB W3.ttc',
        '/System/Library/Fonts/STHeiti Light.ttc',
        '/System/Library/Fonts/STHeiti Medium.ttc'
    ]:
        if os.path.exists(_p):
            try:
                fontManager.addfont(_p)
                FONT_CN = FontProperties(fname=_p)
                plt.rcParams['font.family'] = 'sans-serif'
                plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Hiragino Sans GB', 'STHeiti', 'DejaVu Sans']
                break
            except Exception:
                continue
plt.rcParams['axes.unicode_minus'] = False

# 设置图表样式
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


class ReportGenerator:
    """报表生成器"""
    
    def __init__(self):
        self.output_dir = "reports"
        self.charts_dir = "charts"
        self.templates_dir = "templates"
        
        # 创建输出目录
        for directory in [self.output_dir, self.charts_dir, self.templates_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
    
    def generate_comprehensive_report(self, analysis_results: List[Dict], output_format: str = "pdf") -> str:
        """生成综合报表"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if output_format.lower() == "pdf":
            return self._generate_pdf_report(analysis_results, timestamp)
        elif output_format.lower() == "excel":
            return self._generate_excel_report(analysis_results, timestamp)
        else:
            raise ValueError(f"不支持的输出格式: {output_format}")
    
    def _generate_pdf_report(self, analysis_results: List[Dict], timestamp: str) -> str:
        """生成PDF报表"""
        filename = f"financial_analysis_report_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with PdfPages(filepath) as pdf:
                # 封面页
                self._create_cover_page(pdf, analysis_results)
                
                # 执行摘要
                self._create_executive_summary(pdf, analysis_results)
                
                # 各公司详细分析
                for result in analysis_results:
                    self._create_company_analysis_page(pdf, result)
                
                # 对比分析
                if len(analysis_results) > 1:
                    self._create_comparison_analysis(pdf, analysis_results)
                
                # 图表汇总
                self._create_charts_summary(pdf, analysis_results)
                
                logger.info(f"PDF报表生成完成: {filepath}")
                return filepath
                
        except Exception as e:
            logger.error(f"生成PDF报表失败: {e}")
            raise
    
    def _create_cover_page(self, pdf: PdfPages, analysis_results: List[Dict]):
        """创建封面页"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))  # A4尺寸
        ax.axis('off')
        
        # 标题
        _title = 'A股上市公司财务分析报告' if FONT_CN else 'Financial Analysis Report'
        fig.suptitle(_title, fontsize=24, fontweight='bold', y=0.8, fontproperties=FONT_CN)
        
        # 副标题
        _subtitle = (
            f'基于杜邦分析法的专业财务评估\n生成时间: {datetime.now().strftime("%Y年%m月%d日")}'
            if FONT_CN
            else f'Dupont-based evaluation\nGenerated: {datetime.now().strftime("%Y-%m-%d")}'
        )
        ax.text(0.5, 0.6, _subtitle, fontsize=14, ha='center', va='center', 
                transform=ax.transAxes, linespacing=2, fontproperties=FONT_CN)
        
        # 分析公司列表
        companies_text = "分析公司:\n" if FONT_CN else "Companies:\n"
        for i, result in enumerate(analysis_results, 1):
            stock_code = result.get("stock_code", "")
            companies_text += f"{i}. {stock_code}\n"
        
        ax.text(0.5, 0.4, companies_text, fontsize=12, ha='center', va='center', 
                transform=ax.transAxes, fontproperties=FONT_CN)
        
        # 页脚
        footer_text = "本报告基于公开财务数据生成，仅供参考" if FONT_CN else "Generated from public financial data; for reference only"
        ax.text(0.5, 0.1, footer_text, fontsize=10, ha='center', va='center', 
                transform=ax.transAxes, style='italic', fontproperties=FONT_CN)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _create_executive_summary(self, pdf: PdfPages, analysis_results: List[Dict]):
        """创建执行摘要"""
        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        ax.axis('off')
        
        # 标题
        ax.set_title('执行摘要' if FONT_CN else 'Executive Summary', fontsize=18, fontweight='bold', pad=20, fontproperties=FONT_CN)
        
        # 摘要内容
        summary_text = self._generate_executive_summary_text(analysis_results)
        
        ax.text(0.1, 0.9, summary_text, fontsize=11, ha='left', va='top', 
                transform=ax.transAxes, wrap=True)
        
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _generate_executive_summary_text(self, analysis_results: List[Dict]) -> str:
        """生成执行摘要文本"""
        summary_parts = []
        
        # 总体分析
        total_companies = len(analysis_results)
        summary_parts.append(f"本次分析涵盖了 {total_companies} 家上市公司，基于最近3年的财务数据进行了杜邦分析。\n")
        
        # ROE分析
        roe_values = []
        for result in analysis_results:
            dupont_data = result.get("dupont_decomposition", {})
            if dupont_data:
                latest_year = max(dupont_data.keys())
                roe = dupont_data[latest_year].get("dupont_components", {}).get("roe", 0)
                roe_values.append(roe)
        
        if roe_values:
            avg_roe = np.mean(roe_values)
            summary_parts.append(f"平均净资产收益率(ROE)为 {avg_roe:.2f}%，")
            
            if avg_roe >= 15:
                summary_parts.append("整体盈利能力优秀。\n")
            elif avg_roe >= 10:
                summary_parts.append("整体盈利能力良好。\n")
            elif avg_roe >= 5:
                summary_parts.append("整体盈利能力一般。\n")
            else:
                summary_parts.append("整体盈利能力较弱，需要关注。\n")
        
        # 趋势分析
        improving_companies = 0
        declining_companies = 0
        
        for result in analysis_results:
            trend_analysis = result.get("trend_analysis", {})
            roe_trend = trend_analysis.get("roe_trend", {}).get("trend_direction", "")
            
            if roe_trend == "increasing":
                improving_companies += 1
            elif roe_trend == "decreasing":
                declining_companies += 1
        
        if improving_companies > 0 or declining_companies > 0:
            summary_parts.append(f"其中 {improving_companies} 家公司ROE呈上升趋势，")
            summary_parts.append(f"{declining_companies} 家公司ROE呈下降趋势。\n")
        
        summary_parts.append("\n详细分析结果请参见各公司具体分析章节。")
        
        return "".join(summary_parts)
    
    def _create_company_analysis_page(self, pdf: PdfPages, analysis_result: Dict):
        """创建公司分析页面"""
        stock_code = analysis_result.get("stock_code", "")
        
        # 创建多个图表
        fig = plt.figure(figsize=(8.27, 11.69))
        
        # 杜邦分析趋势图
        ax1 = plt.subplot2grid((3, 2), (0, 0), colspan=2)
        self._plot_dupont_trends(ax1, analysis_result)
        
        # ROE分解饼图
        ax2 = plt.subplot2grid((3, 2), (1, 0))
        self._plot_roe_decomposition_pie(ax2, analysis_result)
        
        # 财务比率雷达图
        ax3 = plt.subplot2grid((3, 2), (1, 1))
        self._plot_financial_radar(ax3, analysis_result)
        
        # 关键指标表格
        ax4 = plt.subplot2grid((3, 2), (2, 0), colspan=2)
        self._plot_key_metrics_table(ax4, analysis_result)
        
        plt.suptitle(f'{stock_code} 杜邦分析详情' if FONT_CN else f'{stock_code} Dupont Analysis Details', fontsize=16, fontweight='bold', fontproperties=FONT_CN)
        plt.tight_layout()
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _plot_dupont_trends(self, ax, analysis_result: Dict):
        """绘制杜邦趋势图"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        if not dupont_data:
            return
        
        years = sorted(dupont_data.keys())
        roe_values = [dupont_data[year]["dupont_components"]["roe"] for year in years]
        net_margin_values = [dupont_data[year]["dupont_components"]["net_profit_margin"] for year in years]
        asset_turnover_values = [dupont_data[year]["dupont_components"]["asset_turnover"] * 100 for year in years]
        
        ax.plot(years, roe_values, marker='o', label='ROE (%)', linewidth=2)
        ax.plot(years, net_margin_values, marker='s', label='净利润率 (%)', linewidth=2)
        ax.plot(years, asset_turnover_values, marker='^', label='总资产周转率 (×100)', linewidth=2)
        
        ax.set_title('杜邦分析趋势图' if FONT_CN else 'Dupont Trend', fontproperties=FONT_CN)
        ax.set_xlabel('年份' if FONT_CN else 'Year', fontproperties=FONT_CN)
        ax.set_ylabel('百分比 / 比率' if FONT_CN else 'Percentage / Ratio', fontproperties=FONT_CN)
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_roe_decomposition_pie(self, ax, analysis_result: Dict):
        """绘制ROE分解饼图"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        if not dupont_data:
            return
        
        latest_year = max(dupont_data.keys())
        components = dupont_data[latest_year]["dupont_components"]
        
        # 简化的ROE分解展示
        labels = ['净利润率', '总资产周转率', '权益乘数'] if FONT_CN else ['Net Profit Margin', 'Asset Turnover', 'Equity Multiplier']
        sizes = [
            components["net_profit_margin"],
            components["asset_turnover"] * 10,  # 放大显示
            components["equity_multiplier"] * 5   # 放大显示
        ]
        
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.set_title(f'{latest_year}年 ROE分解' if FONT_CN else f'{latest_year} ROE Decomposition', fontproperties=FONT_CN)
    
    def _plot_financial_radar(self, ax, analysis_result: Dict):
        """绘制财务雷达图"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        if not dupont_data:
            return
        
        latest_year = max(dupont_data.keys())
        components = dupont_data[latest_year]["dupont_components"]
        
        # 财务指标
        categories = ['ROE', '净利润率', '总资产周转率', '权益乘数', 'ROA']
        values = [
            min(components["roe"] / 20 * 100, 100),  # ROE标准化到100
            components["net_profit_margin"],
            components["asset_turnover"] * 20,  # 放大显示
            components["equity_multiplier"] * 20,  # 放大显示
            components["roa"] * 2  # 放大显示
        ]
        
        # 创建雷达图
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        values += values[:1]  # 闭合图形
        angles += angles[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2)
        ax.fill(angles, values, alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories)
        ax.set_ylim(0, 100)
        ax.set_title('财务指标雷达图')
    
    def _plot_key_metrics_table(self, ax, analysis_result: Dict):
        """绘制关键指标表格"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        if not dupont_data:
            return
        
        latest_year = max(dupont_data.keys())
        components = dupont_data[latest_year]["dupont_components"]
        
        # 创建表格数据
        table_data = [
            ['指标', '数值', '评级'],
            ['ROE (%)', f'{components["roe"]:.2f}', self._rate_roe(components["roe"])],
            ['净利润率 (%)', f'{components["net_profit_margin"]:.2f}', self._rate_profitability(components["net_profit_margin"])],
            ['总资产周转率', f'{components["asset_turnover"]:.3f}', self._rate_efficiency(components["asset_turnover"])],
            ['权益乘数', f'{components["equity_multiplier"]:.2f}', self._rate_leverage(components["equity_multiplier"])],
            ['ROA (%)', f'{components["roa"]:.2f}', self._rate_roa(components["roa"])]
        ]
        
        table = ax.table(cellText=table_data[1:], colLabels=table_data[0], 
                        cellLoc='center', loc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 1.5)
        
        # 设置表格样式
        for i in range(len(table_data[0])):
            table[(0, i)].set_facecolor('#4CAF50')
            table[(0, i)].set_text_props(weight='bold', color='white')
        
        ax.axis('off')
        ax.set_title('关键财务指标')
    
    def _rate_roe(self, roe: float) -> str:
        """ROE评级"""
        if roe >= 15:
            return "优秀"
        elif roe >= 10:
            return "良好"
        elif roe >= 5:
            return "一般"
        else:
            return "较差"
    
    def _rate_profitability(self, margin: float) -> str:
        """盈利能力评级"""
        if margin >= 15:
            return "优秀"
        elif margin >= 10:
            return "良好"
        elif margin >= 5:
            return "一般"
        else:
            return "较差"
    
    def _rate_efficiency(self, turnover: float) -> str:
        """效率评级"""
        if turnover >= 1.0:
            return "优秀"
        elif turnover >= 0.7:
            return "良好"
        elif turnover >= 0.4:
            return "一般"
        else:
            return "较差"
    
    def _rate_leverage(self, multiplier: float) -> str:
        """杠杆评级"""
        if multiplier >= 3.0:
            return "高风险"
        elif multiplier >= 2.0:
            return "中等风险"
        elif multiplier >= 1.5:
            return "低风险"
        else:
            return "极低风险"
    
    def _rate_roa(self, roa: float) -> str:
        """ROA评级"""
        if roa >= 10:
            return "优秀"
        elif roa >= 7:
            return "良好"
        elif roa >= 4:
            return "一般"
        else:
            return "较差"
    
    def _create_comparison_analysis(self, pdf: PdfPages, analysis_results: List[Dict]):
        """创建对比分析页面"""
        fig = plt.figure(figsize=(8.27, 11.69))
        
        # ROE对比图
        ax1 = plt.subplot2grid((3, 2), (0, 0), colspan=2)
        self._plot_roe_comparison(ax1, analysis_results)
        
        # 多维度对比雷达图
        ax2 = plt.subplot2grid((3, 2), (1, 0))
        self._plot_multidimensional_comparison(ax2, analysis_results)
        
        # 排名表
        ax3 = plt.subplot2grid((3, 2), (1, 1))
        self._plot_ranking_table(ax3, analysis_results)
        
        # 行业分析
        ax4 = plt.subplot2grid((3, 2), (2, 0), colspan=2)
        self._plot_industry_analysis(ax4, analysis_results)
        
        plt.suptitle('多公司对比分析' if FONT_CN else 'Multi-company Comparison', fontsize=16, fontweight='bold', fontproperties=FONT_CN)
        plt.tight_layout()
        
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    def _plot_roe_comparison(self, ax, analysis_results: List[Dict]):
        """绘制ROE对比图"""
        companies = []
        roe_values = []
        years_list = []
        
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                years = sorted(dupont_data.keys())
                roes = [dupont_data[year]["dupont_components"]["roe"] for year in years]
                
                companies.append(stock_code)
                roe_values.append(roes)
                years_list = years
        
        # 绘制对比图
        x = np.arange(len(years_list))
        width = 0.8 / len(companies)
        
        for i, (company, roes) in enumerate(zip(companies, roe_values)):
            ax.bar(x + i * width, roes, width, label=company)
        
        ax.set_xlabel('年份' if FONT_CN else 'Year', fontproperties=FONT_CN)
        ax.set_ylabel('ROE (%)', fontproperties=FONT_CN)
        ax.set_title('ROE趋势对比' if FONT_CN else 'ROE Trend Comparison', fontproperties=FONT_CN)
        ax.set_xticks(x + width * (len(companies) - 1) / 2)
        ax.set_xticklabels(years_list)
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_multidimensional_comparison(self, ax, analysis_results: List[Dict]):
        """绘制多维度对比雷达图"""
        # 这里实现多维度对比雷达图
        pass
    
    def _plot_ranking_table(self, ax, analysis_results: List[Dict]):
        """绘制排名表"""
        # 这里实现排名表
        pass
    
    def _plot_industry_analysis(self, ax, analysis_results: List[Dict]):
        """绘制行业分析图"""
        # 这里实现行业分析图
        pass
    
    def _create_charts_summary(self, pdf: PdfPages, analysis_results: List[Dict]):
        """创建图表汇总页面"""
        # 这里实现图表汇总
        pass
    
    def _generate_excel_report(self, analysis_results: List[Dict], timestamp: str) -> str:
        """生成Excel报表"""
        filename = f"financial_analysis_report_{timestamp}.xlsx"
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # 汇总表
                summary_df = self._create_summary_dataframe(analysis_results)
                summary_df.to_excel(writer, sheet_name='汇总分析', index=False)
                
                # 各公司详细数据
                for result in analysis_results:
                    stock_code = result.get("stock_code", "")
                    company_df = self._create_company_dataframe(result)
                    company_df.to_excel(writer, sheet_name=f'{stock_code}_详细', index=False)
                
                # 对比分析表
                if len(analysis_results) > 1:
                    comparison_df = self._create_comparison_dataframe(analysis_results)
                    comparison_df.to_excel(writer, sheet_name='对比分析', index=False)
                
                logger.info(f"Excel报表生成完成: {filepath}")
                return filepath
                
        except Exception as e:
            logger.error(f"生成Excel报表失败: {e}")
            raise
    
    def _create_summary_dataframe(self, analysis_results: List[Dict]) -> pd.DataFrame:
        """创建汇总数据表"""
        summary_data = []
        
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                components = dupont_data[latest_year]["dupont_components"]
                
                summary_row = {
                    "股票代码": stock_code,
                    "最新年份": latest_year,
                    "ROE (%)": round(components["roe"], 2),
                    "净利润率 (%)": round(components["net_profit_margin"], 2),
                    "总资产周转率": round(components["asset_turnover"], 3),
                    "权益乘数": round(components["equity_multiplier"], 2),
                    "ROA (%)": round(components["roa"], 2)
                }
                
                summary_data.append(summary_row)
        
        return pd.DataFrame(summary_data)
    
    def _create_company_dataframe(self, analysis_result: Dict) -> pd.DataFrame:
        """创建公司详细数据表"""
        dupont_data = analysis_result.get("dupont_decomposition", {})
        
        if not dupont_data:
            return pd.DataFrame()
        
        company_data = []
        
        for year, data in dupont_data.items():
            components = data.get("dupont_components", {})
            
            row = {
                "年份": year,
                "ROE (%)": round(components.get("roe", 0), 2),
                "净利润率 (%)": round(components.get("net_profit_margin", 0), 2),
                "总资产周转率": round(components.get("asset_turnover", 0), 3),
                "权益乘数": round(components.get("equity_multiplier", 0), 2),
                "ROA (%)": round(components.get("roa", 0), 2)
            }
            
            company_data.append(row)
        
        return pd.DataFrame(company_data)
    
    def _create_comparison_dataframe(self, analysis_results: List[Dict]) -> pd.DataFrame:
        """创建对比分析数据表"""
        # 这里实现对比分析数据表
        return pd.DataFrame()
    
    def create_interactive_dashboard(self, analysis_results: List[Dict]) -> str:
        """创建交互式仪表板"""
        try:
            # 创建交互式图表
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('ROE趋势对比', '杜邦分析分解', '财务比率雷达图', '盈利能力分析'),
                specs=[[{"secondary_y": False}, {"type": "domain"}],
                       [{"type": "polar"}, {"secondary_y": True}]]
            )
            
            # ROE趋势对比
            self._add_roe_trend_chart(fig, analysis_results, row=1, col=1)
            
            # 杜邦分析分解饼图
            self._add_dupont_pie_chart(fig, analysis_results, row=1, col=2)
            
            # 财务比率雷达图
            self._add_financial_radar_chart(fig, analysis_results, row=2, col=1)
            
            # 盈利能力分析
            self._add_profitability_chart(fig, analysis_results, row=2, col=2)
            
            # 更新布局
            fig.update_layout(
                title_text="A股上市公司财务分析仪表板",
                title_x=0.5,
                height=800,
                showlegend=True
            )
            
            # 保存为HTML文件
            filename = f"interactive_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            filepath = os.path.join(self.output_dir, filename)
            
            fig.write_html(filepath)
            logger.info(f"交互式仪表板生成完成: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"创建交互式仪表板失败: {e}")
            raise
    
    def _add_roe_trend_chart(self, fig, analysis_results: List[Dict], row: int, col: int):
        """添加ROE趋势图"""
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                years = sorted(dupont_data.keys())
                roes = [dupont_data[year]["dupont_components"]["roe"] for year in years]
                
                fig.add_trace(
                    go.Scatter(x=years, y=roes, mode='lines+markers', name=stock_code),
                    row=row, col=col
                )
        
        fig.update_xaxes(title_text="年份", row=row, col=col)
        fig.update_yaxes(title_text="ROE (%)", row=row, col=col)
    
    def _add_dupont_pie_chart(self, fig, analysis_results: List[Dict], row: int, col: int):
        """添加杜邦分析饼图"""
        if analysis_results:
            result = analysis_results[0]  # 显示第一个公司
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                components = dupont_data[latest_year]["dupont_components"]
                
                labels = ['净利润率', '总资产周转率', '权益乘数']
                values = [
                    components["net_profit_margin"],
                    components["asset_turnover"] * 10,
                    components["equity_multiplier"] * 5
                ]
                
                fig.add_trace(
                    go.Pie(labels=labels, values=values, name=result.get("stock_code", "")),
                    row=row, col=col
                )
    
    def _add_financial_radar_chart(self, fig, analysis_results: List[Dict], row: int, col: int):
        """添加财务雷达图"""
        if analysis_results:
            result = analysis_results[0]
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                components = dupont_data[latest_year]["dupont_components"]
                
                categories = ['ROE', '净利润率', '总资产周转率', '权益乘数', 'ROA']
                values = [
                    min(components["roe"] / 20 * 100, 100),
                    components["net_profit_margin"],
                    components["asset_turnover"] * 20,
                    components["equity_multiplier"] * 20,
                    components["roa"] * 2
                ]
                
                fig.add_trace(
                    go.Scatterpolar(r=values, theta=categories, fill='toself', 
                                  name=result.get("stock_code", "")),
                    row=row, col=col
                )
                
                fig.update_polars(radialaxis=dict(visible=True, range=[0, 100]), row=row, col=col)
    
    def _add_profitability_chart(self, fig, analysis_results: List[Dict], row: int, col: int):
        """添加盈利能力分析图"""
        companies = []
        profit_margins = []
        
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                components = dupont_data[latest_year]["dupont_components"]
                
                companies.append(stock_code)
                profit_margins.append(components["net_profit_margin"])
        
        fig.add_trace(
            go.Bar(x=companies, y=profit_margins, name="净利润率"),
            row=row, col=col
        )
        
        fig.update_xaxes(title_text="公司", row=row, col=col)
        fig.update_yaxes(title_text="净利润率 (%)", row=row, col=col)


if __name__ == "__main__":
    # 测试报表生成功能
    from data_collector import StockDataCollector
    from financial_processor import FinancialDataProcessor
    from dupont_analyzer import DupontAnalyzer
    
    # 创建测试数据
    collector = StockDataCollector()
    processor = FinancialDataProcessor()
    analyzer = DupontAnalyzer()
    report_generator = ReportGenerator()
    
    # 分析多个公司
    stock_codes = ["000001", "600036", "600519"]
    analysis_results = []
    
    for stock_code in stock_codes:
        raw_data = collector.get_financial_data(stock_code, years=2)
        processed_data = processor.process_financial_data(raw_data)
        analysis_result = analyzer.perform_dupont_analysis(processed_data)
        analysis_results.append(analysis_result)
    
    # 生成综合报表
    try:
        pdf_path = report_generator.generate_comprehensive_report(analysis_results, "pdf")
        print(f"PDF报表生成成功: {pdf_path}")
        
        excel_path = report_generator.generate_comprehensive_report(analysis_results, "excel")
        print(f"Excel报表生成成功: {excel_path}")
        
        dashboard_path = report_generator.create_interactive_dashboard(analysis_results)
        print(f"交互式仪表板生成成功: {dashboard_path}")
        
    except Exception as e:
        print(f"报表生成失败: {e}")