#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股上市公司财务分析系统 - 主程序
集成所有模块，提供用户界面
"""

import sys
import os
import argparse
import logging
from typing import List, Optional
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich import print as rprint

# 导入自定义模块
from data_collector import StockDataCollector
from financial_processor import FinancialDataProcessor
from dupont_analyzer import DupontAnalyzer
from report_generator import ReportGenerator
from config import REPORT_CONFIG

# 设置日志（确保日志目录存在，避免首次运行崩溃）
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/dupont_analysis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 创建控制台
console = Console()


class DupontAnalysisSystem:
    """杜邦分析系统主类"""
    
    def __init__(self):
        self.collector = StockDataCollector()
        self.processor = FinancialDataProcessor()
        self.analyzer = DupontAnalyzer()
        self.report_generator = ReportGenerator()
        self.analysis_results = []
    
    def run(self):
        """运行系统"""
        self.show_welcome_screen()
        
        while True:
            choice = self.show_main_menu()
            
            if choice == "1":
                self.single_company_analysis()
            elif choice == "2":
                self.multiple_companies_analysis()
            elif choice == "3":
                self.view_analysis_history()
            elif choice == "4":
                self.export_reports()
            elif choice == "5":
                self.system_settings()
            elif choice == "6":
                self.show_help()
            elif choice == "0":
                self.exit_system()
                break
            else:
                rprint("[red]无效选择，请重新输入！[/red]")
    
    def show_welcome_screen(self):
        """显示欢迎界面"""
        welcome_text = """
[bold cyan]╔══════════════════════════════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]                                                                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [bold yellow]A股上市公司财务分析系统[/bold yellow]                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]                                                                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [white]基于杜邦分析法的专业财务评估工具[/white]                      [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]                                                                              [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]功能特点：[/dim white]                                      [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]• 自动采集A股上市公司财务数据[/dim white]                  [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]• 杜邦分析三因素分解[/dim white]                           [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]• 多公司对比分析[/dim white]                               [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]• 专业BI报表生成[/dim white]                               [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim white]• 支持PDF/Excel导出[/dim white]                          [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]                                                                              [bold cyan]║[/bold cyan]
[bold cyan]╚══════════════════════════════════════════════════════════════════════════════╝[/bold cyan]
        """
        console.print(Panel(welcome_text, expand=False))
        
        # 显示系统信息
        system_info = f"""
[dim]系统版本: v1.0.0[/dim]
[dim]数据更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]
[dim]缓存状态: 已启用[/dim]
        """
        console.print(system_info)
    
    def show_main_menu(self) -> str:
        """显示主菜单"""
        menu_text = """
[bold green]主菜单[/bold green]

[white]1. [cyan]单公司杜邦分析[/cyan][/white]
[white]2. [cyan]多公司对比分析[/cyan][/white]
[white]3. [cyan]查看分析历史[/cyan][/white]
[white]4. [cyan]导出分析报告[/cyan][/white]
[white]5. [cyan]系统设置[/cyan][/white]
[white]6. [cyan]帮助与说明[/cyan][/white]
[white]0. [red]退出系统[/red][/white]
        """
        
        console.print(Panel(menu_text, title="功能选择", expand=False))
        return Prompt.ask("请选择功能", choices=["0", "1", "2", "3", "4", "5", "6"], default="1")
    
    def single_company_analysis(self):
        """单公司分析"""
        console.print("\n[bold blue]单公司杜邦分析[/bold blue]")
        
        # 输入股票代码或名称
        query = Prompt.ask("请输入股票代码或公司名称")
        
        # 搜索股票
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            search_task = progress.add_task("正在搜索股票...", total=None)
            search_results = self.collector.search_stock(query)
            progress.update(search_task, completed=True)
        
        if not search_results:
            rprint(f"[red]未找到匹配的股票: {query}[/red]")
            return
        
        # 显示搜索结果
        self.show_search_results(search_results)
        
        # 选择股票
        if len(search_results) == 1:
            selected_stock = search_results[0]
        else:
            choices = [str(i) for i in range(1, len(search_results) + 1)]
            choice = Prompt.ask("请选择股票", choices=choices)
            selected_stock = search_results[int(choice) - 1]
        
        stock_code = selected_stock["code"]
        stock_name = selected_stock["name"]
        
        rprint(f"\n[green]已选择: {stock_code} - {stock_name}[/green]")
        
        # 执行分析
        self.analyze_company(stock_code, stock_name)
    
    def multiple_companies_analysis(self):
        """多公司对比分析"""
        console.print("\n[bold blue]多公司对比分析[/bold blue]")
        
        stock_codes = []
        
        while True:
            query = Prompt.ask("请输入股票代码或公司名称 (输入'完成'结束)")
            
            if query.lower() in ['完成', 'done', 'finish']:
                break
            
            # 搜索股票
            search_results = self.collector.search_stock(query)
            
            if not search_results:
                rprint(f"[red]未找到匹配的股票: {query}[/red]")
                continue
            
            # 显示搜索结果并选择
            self.show_search_results(search_results)
            
            if len(search_results) == 1:
                selected_stock = search_results[0]
            else:
                choices = [str(i) for i in range(1, len(search_results) + 1)]
                choice = Prompt.ask("请选择股票", choices=choices)
                selected_stock = search_results[int(choice) - 1]
            
            stock_code = selected_stock["code"]
            stock_codes.append(stock_code)
            
            rprint(f"[green]已添加: {stock_code} - {selected_stock['name']}[/green]")
            rprint(f"[dim]当前已选择 {len(stock_codes)} 家公司[/dim]")
        
        if not stock_codes:
            rprint("[yellow]未选择任何公司，返回主菜单[/yellow]")
            return
        
        # 执行多公司分析
        self.analyze_multiple_companies(stock_codes)
    
    def show_search_results(self, search_results: List[dict]):
        """显示搜索结果"""
        table = Table(title="搜索结果")
        table.add_column("序号", style="cyan", width=6)
        table.add_column("股票代码", style="magenta", width=12)
        table.add_column("公司名称", style="green", width=20)
        table.add_column("市场", style="yellow", width=8)
        
        for i, stock in enumerate(search_results, 1):
            table.add_row(
                str(i),
                stock["code"],
                stock["name"],
                stock["market"]
            )
        
        console.print(table)
    
    def analyze_company(self, stock_code: str, stock_name: str):
        """分析单个公司"""
        try:
            # 数据采集
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                # 采集财务数据
                collect_task = progress.add_task(f"正在采集 {stock_code} 的财务数据...", total=None)
                raw_data = self.collector.get_financial_data(stock_code, years=3)
                progress.update(collect_task, completed=True)
                
                # 处理财务数据
                process_task = progress.add_task("正在处理财务数据...", total=None)
                processed_data = self.processor.process_financial_data(raw_data)
                progress.update(process_task, completed=True)
                
                # 执行杜邦分析
                analyze_task = progress.add_task("正在执行杜邦分析...", total=None)
                analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
                progress.update(analyze_task, completed=True)
            
            # 显示分析结果
            self.display_analysis_results(analysis_result, stock_name)
            
            # 保存分析结果
            self.analysis_results.append(analysis_result)
            
            # 询问是否生成报告
            if Confirm.ask("是否生成详细分析报告?"):
                self.generate_individual_report(analysis_result)
            
        except Exception as e:
            logger.error(f"分析公司失败 {stock_code}: {e}")
            rprint(f"[red]分析失败: {e}[/red]")
    
    def analyze_multiple_companies(self, stock_codes: List[str]):
        """分析多个公司"""
        analysis_results = []
        
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                for i, stock_code in enumerate(stock_codes):
                    # 搜索股票信息
                    search_results = self.collector.search_stock(stock_code)
                    if not search_results:
                        rprint(f"[yellow]跳过无效股票代码: {stock_code}[/yellow]")
                        continue
                    
                    stock_name = search_results[0]["name"]
                    
                    # 分析任务
                    task = progress.add_task(f"正在分析 {stock_code} - {stock_name} ({i+1}/{len(stock_codes)})...", total=None)
                    
                    # 执行分析
                    raw_data = self.collector.get_financial_data(stock_code, years=3)
                    processed_data = self.processor.process_financial_data(raw_data)
                    analysis_result = self.analyzer.perform_dupont_analysis(processed_data)
                    
                    analysis_results.append(analysis_result)
                    progress.update(task, completed=True)
            
            # 显示对比分析结果
            self.display_comparison_results(analysis_results)
            
            # 保存分析结果
            self.analysis_results.extend(analysis_results)
            
            # 询问是否生成对比报告
            if Confirm.ask("是否生成对比分析报告?"):
                self.generate_comparison_report(analysis_results)
            
        except Exception as e:
            logger.error(f"多公司分析失败: {e}")
            rprint(f"[red]分析失败: {e}[/red]")
    
    def display_analysis_results(self, analysis_result: dict, stock_name: str):
        """显示分析结果"""
        stock_code = analysis_result.get("stock_code", "")
        
        # 创建结果显示表格
        table = Table(title=f"{stock_code} - {stock_name} 杜邦分析结果")
        table.add_column("指标", style="cyan", width=15)
        table.add_column("数值", style="magenta", width=12)
        table.add_column("评级", style="green", width=10)
        table.add_column("说明", style="yellow", width=25)
        
        # 获取最新年份数据
        dupont_data = analysis_result.get("dupont_decomposition", {})
        if dupont_data:
            latest_year = max(dupont_data.keys())
            components = dupont_data[latest_year]["dupont_components"]
            
            # 添加指标行
            roe = components.get("roe", 0)
            net_margin = components.get("net_profit_margin", 0)
            asset_turnover = components.get("asset_turnover", 0)
            equity_multiplier = components.get("equity_multiplier", 0)
            
            table.add_row("ROE", f"{roe:.2f}%", self._rate_roe(roe), "净资产收益率")
            table.add_row("净利润率", f"{net_margin:.2f}%", self._rate_profitability(net_margin), "盈利能力指标")
            table.add_row("总资产周转率", f"{asset_turnover:.3f}", self._rate_efficiency(asset_turnover), "运营效率指标")
            table.add_row("权益乘数", f"{equity_multiplier:.2f}", self._rate_leverage(equity_multiplier), "财务杠杆指标")
        
        console.print(table)
        
        # 显示趋势分析
        trend_analysis = analysis_result.get("trend_analysis", {})
        if trend_analysis:
            roe_trend = trend_analysis.get("roe_trend", {})
            trend_direction = roe_trend.get("trend_direction", "")
            average_roe = roe_trend.get("average_roe", 0)
            
            trend_text = f"ROE趋势: {self._get_trend_description(trend_direction)}"
            rprint(f"\n[bold]{trend_text}[/bold]")
            rprint(f"平均ROE: {average_roe:.2f}%")
        
        # 显示改进建议
        suggestions = analysis_result.get("improvement_suggestions", [])
        if suggestions:
            rprint("\n[bold green]改进建议:[/bold green]")
            for i, suggestion in enumerate(suggestions, 1):
                rprint(f"{i}. {suggestion}")
    
    def display_comparison_results(self, analysis_results: List[dict]):
        """显示对比分析结果"""
        # 创建对比表格
        table = Table(title="多公司杜邦分析对比")
        table.add_column("公司代码", style="cyan", width=12)
        table.add_column("ROE (%)", style="magenta", width=10)
        table.add_column("净利润率 (%)", style="green", width=12)
        table.add_column("总资产周转率", style="yellow", width=12)
        table.add_column("权益乘数", style="blue", width=10)
        table.add_column("ROA (%)", style="red", width=10)
        
        # 提取对比数据
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                components = dupont_data[latest_year]["dupont_components"]
                
                table.add_row(
                    stock_code,
                    f"{components.get('roe', 0):.2f}",
                    f"{components.get('net_profit_margin', 0):.2f}",
                    f"{components.get('asset_turnover', 0):.3f}",
                    f"{components.get('equity_multiplier', 0):.2f}",
                    f"{components.get('roa', 0):.2f}"
                )
        
        console.print(table)
        
        # 显示排名
        if len(analysis_results) > 1:
            self.show_company_ranking(analysis_results)
    
    def show_company_ranking(self, analysis_results: List[dict]):
        """显示公司排名"""
        # 按ROE排序
        ranked_companies = []
        for result in analysis_results:
            stock_code = result.get("stock_code", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            if dupont_data:
                latest_year = max(dupont_data.keys())
                roe = dupont_data[latest_year]["dupont_components"]["roe"]
                ranked_companies.append((stock_code, roe))
        
        ranked_companies.sort(key=lambda x: x[1], reverse=True)
        
        # 显示排名表格
        ranking_table = Table(title="ROE排名")
        ranking_table.add_column("排名", style="cyan", width=6)
        ranking_table.add_column("公司代码", style="magenta", width=12)
        ranking_table.add_column("ROE (%)", style="green", width=10)
        ranking_table.add_column("评级", style="yellow", width=10)
        
        for i, (stock_code, roe) in enumerate(ranked_companies, 1):
            ranking_table.add_row(
                str(i),
                stock_code,
                f"{roe:.2f}",
                self._rate_roe(roe)
            )
        
        console.print(ranking_table)
    
    def generate_individual_report(self, analysis_result: dict):
        """生成单个公司报告"""
        try:
            stock_code = analysis_result.get("stock_code", "")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                report_task = progress.add_task(f"正在生成 {stock_code} 的分析报告...", total=None)
                
                # 生成报告
                report_path = self.report_generator.generate_comprehensive_report(
                    [analysis_result], 
                    output_format="pdf"
                )
                
                progress.update(report_task, completed=True)
            
            rprint(f"[green]报告生成成功: {report_path}[/green]")
            
            # 询问是否生成其他格式
            if Confirm.ask("是否生成Excel格式报告?"):
                excel_path = self.report_generator.generate_comprehensive_report(
                    [analysis_result], 
                    output_format="excel"
                )
                rprint(f"[green]Excel报告生成成功: {excel_path}[/green]")
            
            # 询问是否生成交互式仪表板
            if Confirm.ask("是否生成交互式仪表板?"):
                dashboard_path = self.report_generator.create_interactive_dashboard([analysis_result])
                rprint(f"[green]交互式仪表板生成成功: {dashboard_path}[/green]")
            
        except Exception as e:
            logger.error(f"生成报告失败: {e}")
            rprint(f"[red]生成报告失败: {e}[/red]")
    
    def generate_comparison_report(self, analysis_results: List[dict]):
        """生成对比分析报告"""
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
            ) as progress:
                report_task = progress.add_task("正在生成对比分析报告...", total=None)
                
                # 生成PDF报告
                pdf_path = self.report_generator.generate_comprehensive_report(
                    analysis_results, 
                    output_format="pdf"
                )
                
                progress.update(report_task, completed=True)
            
            rprint(f"[green]对比分析报告生成成功: {pdf_path}[/green]")
            
            # 生成Excel报告
            if Confirm.ask("是否生成Excel格式对比报告?"):
                excel_path = self.report_generator.generate_comprehensive_report(
                    analysis_results, 
                    output_format="excel"
                )
                rprint(f"[green]Excel对比报告生成成功: {excel_path}[/green]")
            
            # 生成交互式仪表板
            if Confirm.ask("是否生成对比分析交互式仪表板?"):
                dashboard_path = self.report_generator.create_interactive_dashboard(analysis_results)
                rprint(f"[green]交互式对比仪表板生成成功: {dashboard_path}[/green]")
            
        except Exception as e:
            logger.error(f"生成对比报告失败: {e}")
            rprint(f"[red]生成对比报告失败: {e}[/red]")
    
    def view_analysis_history(self):
        """查看分析历史"""
        if not self.analysis_results:
            rprint("[yellow]暂无分析历史记录[/yellow]")
            return
        
        console.print("\n[bold blue]分析历史记录[/bold blue]")
        
        history_table = Table(title="历史分析记录")
        history_table.add_column("序号", style="cyan", width=6)
        history_table.add_column("股票代码", style="magenta", width=12)
        history_table.add_column("分析时间", style="green", width=20)
        history_table.add_column("ROE (%)", style="yellow", width=10)
        
        for i, result in enumerate(self.analysis_results, 1):
            stock_code = result.get("stock_code", "")
            analysis_date = result.get("analysis_date", "")
            dupont_data = result.get("dupont_decomposition", {})
            
            roe = "N/A"
            if dupont_data:
                latest_year = max(dupont_data.keys())
                roe = f"{dupont_data[latest_year]['dupont_components']['roe']:.2f}"
            
            history_table.add_row(str(i), stock_code, analysis_date[:19], roe)
        
        console.print(history_table)
        
        # 提供重新分析选项
        if Confirm.ask("是否重新查看某个分析结果?"):
            choices = [str(i) for i in range(1, len(self.analysis_results) + 1)]
            choice = Prompt.ask("请选择要查看的记录", choices=choices)
            selected_result = self.analysis_results[int(choice) - 1]
            
            stock_code = selected_result.get("stock_code", "")
            self.display_analysis_results(selected_result, stock_code)
    
    def export_reports(self):
        """导出报告"""
        if not self.analysis_results:
            rprint("[yellow]暂无分析结果可供导出[/yellow]")
            return
        
        console.print("\n[bold blue]导出分析报告[/bold blue]")
        
        # 选择导出格式
        format_choice = Prompt.ask(
            "请选择导出格式",
            choices=["1", "2", "3"],
            default="1"
        )
        
        output_format = ["pdf", "excel", "both"][int(format_choice) - 1]
        
        try:
            if output_format == "pdf":
                report_path = self.report_generator.generate_comprehensive_report(
                    self.analysis_results, "pdf"
                )
            elif output_format == "excel":
                report_path = self.report_generator.generate_comprehensive_report(
                    self.analysis_results, "excel"
                )
            else:  # both
                pdf_path = self.report_generator.generate_comprehensive_report(
                    self.analysis_results, "pdf"
                )
                excel_path = self.report_generator.generate_comprehensive_report(
                    self.analysis_results, "excel"
                )
                report_path = f"{pdf_path} 和 {excel_path}"
            
            rprint(f"[green]报告导出成功: {report_path}[/green]")
            
        except Exception as e:
            logger.error(f"导出报告失败: {e}")
            rprint(f"[red]导出报告失败: {e}[/red]")
    
    def system_settings(self):
        """系统设置"""
        console.print("\n[bold blue]系统设置[/bold blue]")
        
        settings_text = """
[white]1. [cyan]数据缓存设置[/cyan][/white]
[white]2. [cyan]报告输出格式[/cyan][/white]
[white]3. [cyan]数据源配置[/cyan][/white]
[white]4. [cyan]日志级别设置[/cyan][/white]
[white]0. [yellow]返回主菜单[/yellow][/white]
        """
        
        console.print(Panel(settings_text, title="设置选项", expand=False))
        
        choice = Prompt.ask("请选择设置项", choices=["0", "1", "2", "3", "4"], default="0")
        
        if choice == "1":
            self.configure_cache_settings()
        elif choice == "2":
            self.configure_report_format()
        elif choice == "3":
            self.configure_data_sources()
        elif choice == "4":
            self.configure_logging()
    
    def configure_cache_settings(self):
        """配置缓存设置"""
        rprint("\n[bold]数据缓存设置[/bold]")
        # 这里实现缓存设置逻辑
        rprint("[yellow]缓存设置功能开发中...[/yellow]")
    
    def configure_report_format(self):
        """配置报告格式"""
        rprint("\n[bold]报告输出格式设置[/bold]")
        # 这里实现报告格式设置逻辑
        rprint("[yellow]报告格式设置功能开发中...[/yellow]")
    
    def configure_data_sources(self):
        """配置数据源"""
        rprint("\n[bold]数据源配置[/bold]")
        # 这里实现数据源配置逻辑
        rprint("[yellow]数据源配置功能开发中...[/yellow]")
    
    def configure_logging(self):
        """配置日志级别"""
        rprint("\n[bold]日志级别设置[/bold]")
        # 这里实现日志级别设置逻辑
        rprint("[yellow]日志级别设置功能开发中...[/yellow]")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
[bold green]系统帮助[/bold green]

[bold]杜邦分析法说明：[/bold]
杜邦分析法通过分解净资产收益率(ROE)来评估企业财务表现：
ROE = 净利润率 × 总资产周转率 × 权益乘数

[bold]使用步骤：[/bold]
1. 选择单公司或多公司分析
2. 输入股票代码或公司名称
3. 系统自动采集财务数据
4. 查看分析结果和图表
5. 导出分析报告

[bold]快捷键：[/bold]
• 在主菜单输入对应数字选择功能
• 输入 'q' 或 'quit' 退出当前操作
• 使用上下箭头键浏览历史记录

[bold]数据说明：[/bold]
• 财务数据来源于公开财报
• 分析结果仅供参考
• 建议结合其他分析方法综合判断
        """
        
        console.print(Panel(help_text, title="帮助信息", expand=False))
        
        Prompt.ask("\n按Enter键返回主菜单")
    
    def exit_system(self):
        """退出系统"""
        console.print("\n[bold yellow]感谢使用A股上市公司财务分析系统！[/bold yellow]")
        console.print("[dim]祝您投资顺利，再见！[/dim]")
    
    def _rate_roe(self, roe: float) -> str:
        """ROE评级"""
        if roe >= 15:
            return "[green]优秀[/green]"
        elif roe >= 10:
            return "[yellow]良好[/yellow]"
        elif roe >= 5:
            return "[blue]一般[/blue]"
        else:
            return "[red]较差[/red]"
    
    def _rate_profitability(self, margin: float) -> str:
        """盈利能力评级"""
        if margin >= 15:
            return "[green]优秀[/green]"
        elif margin >= 10:
            return "[yellow]良好[/yellow]"
        elif margin >= 5:
            return "[blue]一般[/blue]"
        else:
            return "[red]较差[/red]"
    
    def _rate_efficiency(self, turnover: float) -> str:
        """效率评级"""
        if turnover >= 1.0:
            return "[green]优秀[/green]"
        elif turnover >= 0.7:
            return "[yellow]良好[/yellow]"
        elif turnover >= 0.4:
            return "[blue]一般[/blue]"
        else:
            return "[red]较差[/red]"
    
    def _rate_leverage(self, multiplier: float) -> str:
        """杠杆评级"""
        if multiplier >= 3.0:
            return "[red]高风险[/red]"
        elif multiplier >= 2.0:
            return "[yellow]中等风险[/yellow]"
        elif multiplier >= 1.5:
            return "[blue]低风险[/blue]"
        else:
            return "[green]极低风险[/green]"
    
    def _get_trend_description(self, trend: str) -> str:
        """获取趋势描述"""
        trend_map = {
            "increasing": "[green]上升趋势[/green]",
            "decreasing": "[red]下降趋势[/red]",
            "stable": "[blue]相对稳定[/blue]",
            "insufficient_data": "[yellow]数据不足[/yellow]"
        }
        return trend_map.get(trend, "[dim]未知趋势[/dim]")


def main():
    """主函数"""
    try:
        # 创建必要的目录
        for directory in ['logs', 'reports', 'cache', 'charts']:
            if not os.path.exists(directory):
                os.makedirs(directory)
        
        # 创建并运行系统
        system = DupontAnalysisSystem()
        system.run()
        
    except KeyboardInterrupt:
        console.print("\n[yellow]用户中断操作，正在退出...[/yellow]")
        sys.exit(0)
    except Exception as e:
        logger.error(f"系统运行失败: {e}")
        console.print(f"[red]系统运行失败: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()