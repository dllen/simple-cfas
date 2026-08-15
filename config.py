#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股上市公司财务分析系统
基于杜邦分析法的专业财务分析工具

功能特点：
- 自动采集A股上市公司财务数据
- 杜邦分析三因素分解
- 多公司对比分析
- BI报表生成与导出
- 可视化图表展示
"""

__version__ = "1.0.0"
__author__ = "Financial Analysis System"
__description__ = "A股上市公司杜邦财务分析系统"

# 项目配置
PROJECT_NAME = "dupont-analysis-system"
VERSION = "1.0.0"

# 数据源配置
DATA_SOURCES = {
    "eastmoney": {
        "name": "东方财富",
        "base_url": "https://emweb.securities.eastmoney.com",
        "financial_report_url": "https://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/Index"
    },
    "sina": {
        "name": "新浪财经",
        "base_url": "https://finance.sina.com.cn",
        "stock_data_url": "https://finance.sina.com.cn/realstock/company"
    },
    "163": {
        "name": "网易财经",
        "base_url": "https://quotes.money.163.com",
        "financial_url": "https://quotes.money.163.com/f10"
    }
}

# 财务指标配置
FINANCIAL_INDICATORS = {
    "profitability": {
        "net_profit_margin": "净利润率",
        "gross_profit_margin": "毛利率",
        "operating_profit_margin": "营业利润率"
    },
    "efficiency": {
        "total_asset_turnover": "总资产周转率",
        "inventory_turnover": "存货周转率",
        "receivables_turnover": "应收账款周转率"
    },
    "leverage": {
        "equity_multiplier": "权益乘数",
        "debt_to_equity": "负债权益比",
        "current_ratio": "流动比率"
    }
}

# 杜邦分析配置
DUPONT_ANALYSIS = {
    "roe_decomposition": {
        "net_profit_margin": "净利润/营业收入",
        "total_asset_turnover": "营业收入/总资产", 
        "equity_multiplier": "总资产/股东权益"
    },
    "target_indicators": [
        "roe", "roa", "net_profit_margin", "asset_turnover", "equity_multiplier"
    ]
}

# 真实数据源配置（akshare 可选集成）
REAL_DATA_CONFIG = {
    "enabled": True,          # 未安装 akshare 或网络不可用时自动回退到模拟数据
    "timeout_seconds": 15     # 单次真实数据请求超时（秒）
}

# 缓存配置
CACHE_CONFIG = {
    "enabled": True,
    "cache_dir": "cache",
    "cache_expiry_days": 7,
    "max_cache_size_mb": 100
}

# 报告配置
REPORT_CONFIG = {
    "formats": ["pdf", "excel"],
    "template_dir": "templates",
    "output_dir": "reports",
    "charts_dpi": 300,
    "page_size": "A4"
}

# 日志配置
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "logs/dupont_analysis.log",
    "max_bytes": 10485760,  # 10MB
    "backup_count": 5
}