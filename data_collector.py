#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股数据采集模块
负责从各大财经网站采集上市公司财务数据
"""

import requests
import pandas as pd
import time
import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote
import logging
from config import DATA_SOURCES, CACHE_CONFIG
from real_data_source import AkshareAdapter
import sqlite3
import os

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



# 内置常见A股列表：在线搜索接口不可达时的兜底数据源
BUILTIN_STOCKS = [
    {"code": "000001", "name": "平安银行", "market": "SZ"},
    {"code": "000002", "name": "万科A", "market": "SZ"},
    {"code": "000333", "name": "美的集团", "market": "SZ"},
    {"code": "000651", "name": "格力电器", "market": "SZ"},
    {"code": "000858", "name": "五粮液", "market": "SZ"},
    {"code": "002594", "name": "比亚迪", "market": "SZ"},
    {"code": "300750", "name": "宁德时代", "market": "SZ"},
    {"code": "600000", "name": "浦发银行", "market": "SH"},
    {"code": "600028", "name": "中国石化", "market": "SH"},
    {"code": "600030", "name": "中信证券", "market": "SH"},
    {"code": "600036", "name": "招商银行", "market": "SH"},
    {"code": "600276", "name": "恒瑞医药", "market": "SH"},
    {"code": "600519", "name": "贵州茅台", "market": "SH"},
    {"code": "600585", "name": "海螺水泥", "market": "SH"},
    {"code": "600900", "name": "长江电力", "market": "SH"},
    {"code": "601088", "name": "中国神华", "market": "SH"},
    {"code": "601166", "name": "兴业银行", "market": "SH"},
    {"code": "601288", "name": "农业银行", "market": "SH"},
    {"code": "601318", "name": "中国平安", "market": "SH"},
    {"code": "601398", "name": "工商银行", "market": "SH"},
    {"code": "601857", "name": "中国石油", "market": "SH"},
    {"code": "601988", "name": "中国银行", "market": "SH"},
]


def search_builtin_stocks(query: str) -> List[Dict]:
    """在内置股票列表中按代码前缀或名称包含关系搜索"""
    q = query.strip()
    if not q:
        return []
    return [s for s in BUILTIN_STOCKS if s["code"].startswith(q) or q in s["name"]]


class StockDataCollector:
    """A股数据采集器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # 初始化缓存
        self.cache_dir = CACHE_CONFIG['cache_dir']
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        self.cache_db = os.path.join(self.cache_dir, 'stock_cache.db')
        self._init_cache_db()

        # 真实数据源（akshare 可选，未安装/不可达时自动回退模拟数据）
        self.real_source = AkshareAdapter()
        self._real_data_failed = set()
    
    def _init_cache_db(self):
        """初始化缓存数据库"""
        conn = sqlite3.connect(self.cache_db)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock_cache (
                stock_code TEXT,
                data_type TEXT,
                year INTEGER,
                quarter INTEGER,
                data TEXT,
                cache_time TIMESTAMP,
                PRIMARY KEY (stock_code, data_type, year, quarter)
            )
        ''')
        conn.commit()
        conn.close()
    
    def _get_cache(self, stock_code: str, data_type: str, year: int, quarter: int) -> Optional[Dict]:
        """获取缓存数据"""
        if not CACHE_CONFIG['enabled']:
            return None
        
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT data, cache_time FROM stock_cache 
                WHERE stock_code = ? AND data_type = ? AND year = ? AND quarter = ?
            ''', (stock_code, data_type, year, quarter))
            
            result = cursor.fetchone()
            if result:
                data, cache_time = result
                cache_time = datetime.fromisoformat(cache_time)
                expiry_time = cache_time + timedelta(days=CACHE_CONFIG['cache_expiry_days'])
                
                if datetime.now() < expiry_time:
                    logger.info(f"从缓存获取数据: {stock_code} - {data_type} - {year}Q{quarter}")
                    return json.loads(data)
                else:
                    logger.info(f"缓存已过期: {stock_code} - {data_type} - {year}Q{quarter}")
            
            conn.close()
        except Exception as e:
            logger.error(f"获取缓存失败: {e}")
        
        return None
    
    def _set_cache(self, stock_code: str, data_type: str, year: int, quarter: int, data: Dict):
        """设置缓存数据"""
        if not CACHE_CONFIG['enabled']:
            return
        
        try:
            conn = sqlite3.connect(self.cache_db)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO stock_cache (stock_code, data_type, year, quarter, data, cache_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (stock_code, data_type, year, quarter, json.dumps(data), datetime.now().isoformat()))
            conn.commit()
            conn.close()
            logger.info(f"缓存数据: {stock_code} - {data_type} - {year}Q{quarter}")
        except Exception as e:
            logger.error(f"设置缓存失败: {e}")
    
    def search_stock(self, query: str) -> List[Dict]:
        """搜索股票代码或名称"""
        q = query.strip()
        if not q:
            return []
        out: List[Dict] = []
        try:
            url = "https://searchapi.eastmoney.com/api/suggest/get"
            params = {"input": q, "type": "3", "count": "20"}
            r = self.session.get(url, params=params, timeout=5)
            r.raise_for_status()
            data = r.json()
            items = data.get("Data") or data.get("QuotationCode") or []
            for it in items:
                code = str(it.get("Code") or it.get("quote_code") or "")
                name = str(it.get("Name") or it.get("name") or "")
                market = str(it.get("Market") or it.get("market") or "")
                if not code or not name:
                    continue
                m = "SZ" if "SZ" in market.upper() or code.startswith("0") else "SH"
                out.append({"code": code.zfill(6), "name": name, "market": m})
        except Exception:
            pass
        try:
            url = f"https://suggest3.sinajs.cn/suggest/type=11&key={quote(q)}"
            r = self.session.get(url, timeout=5)
            r.encoding = "gbk"
            text = r.text or ""
            parts = text.split(";")
            for p in parts:
                if not p or "=" in p:
                    continue
                f = p.split(",")
                if len(f) >= 6:
                    code_field = f[3]
                    if not code_field or len(code_field) < 3:
                        continue
                    mk = code_field[:2].upper()
                    code = code_field[2:]
                    name = f[4] or f[0]
                    m = "SZ" if mk == "SZ" else "SH"
                    out.append({"code": code.zfill(6), "name": name, "market": m})
        except Exception:
            pass
        # 在线接口不可达时，用内置列表兜底，保证搜索始终可用
        out.extend(search_builtin_stocks(q))
        dedup = {}
        for s in out:
            k = f"{s['code']}-{s['market']}"
            if k not in dedup:
                dedup[k] = s
        return list(dedup.values())
    
    def get_financial_data(self, stock_code: str, years: int = 3) -> Dict:
        """获取财务数据"""
        logger.info(f"开始采集财务数据: {stock_code}")
        
        # 获取当前年份
        current_year = datetime.now().year
        
        financial_data = {
            "stock_code": stock_code,
            "data_source": "eastmoney",
            "collection_time": datetime.now().isoformat(),
            "annual_reports": {},
            "quarterly_reports": {}
        }
        
        # 采集年度数据
        for year in range(current_year - years, current_year):
            annual_data = self._get_annual_report(stock_code, year)
            if annual_data:
                financial_data["annual_reports"][str(year)] = annual_data
            
            # 添加延迟避免请求过快
            time.sleep(1)
        
        # 采集季度数据
        for year in range(current_year - years, current_year):
            for quarter in range(1, 5):
                quarterly_data = self._get_quarterly_report(stock_code, year, quarter)
                if quarterly_data:
                    key = f"{year}Q{quarter}"
                    financial_data["quarterly_reports"][key] = quarterly_data
                
                time.sleep(0.5)
        
        logger.info(f"财务数据采集完成: {stock_code}")
        return financial_data
    
    def _get_annual_report(self, stock_code: str, year: int) -> Optional[Dict]:
        """获取年度报告数据"""
        # 检查缓存
        cached_data = self._get_cache(stock_code, "annual", year, 0)
        if cached_data:
            return cached_data

        # 优先尝试真实数据源（akshare），失败则回退模拟数据
        real_key = (stock_code, year)
        if real_key not in self._real_data_failed:
            real_report = self.real_source.fetch_annual_report(stock_code, year)
            if real_report:
                logger.info(f"使用真实财报数据: {stock_code} {year} ({real_report.get('data_source')})")
                self._set_cache(stock_code, "annual", year, 0, real_report)
                return real_report
            self._real_data_failed.add(real_key)
            logger.info(f"真实数据不可用，使用模拟数据: {stock_code} {year}")

        try:
            # 模拟财务数据（基于真实A股公司的典型财务结构）
            
            # 模拟财务数据（基于真实A股公司的典型财务结构）
            mock_data = {
                "year": year,
                "report_type": "annual",
                "income_statement": {
                    "operating_revenue": 50000000000,  # 营业收入
                    "operating_cost": 35000000000,     # 营业成本
                    "gross_profit": 15000000000,       # 毛利
                    "operating_expenses": 8000000000,   # 营业费用
                    "operating_profit": 7000000000,     # 营业利润
                    "net_profit": 5000000000,           # 净利润
                    "eps": 1.25                          # 每股收益
                },
                "balance_sheet": {
                    "total_assets": 100000000000,       # 总资产
                    "total_liabilities": 60000000000,   # 总负债
                    "shareholders_equity": 40000000000, # 股东权益
                    "current_assets": 60000000000,      # 流动资产
                    "current_liabilities": 40000000000, # 流动负债
                    "inventory": 15000000000,           # 存货
                    "accounts_receivable": 20000000000  # 应收账款
                },
                "cash_flow": {
                    "operating_cash_flow": 8000000000,    # 经营活动现金流
                    "investing_cash_flow": -3000000000, # 投资活动现金流
                    "financing_cash_flow": -2000000000, # 筹资活动现金流
                    "net_cash_flow": 3000000000        # 净现金流
                },
                "key_ratios": {
                    "roe": 12.5,                        # 净资产收益率
                    "roa": 5.0,                         # 总资产收益率
                    "net_profit_margin": 10.0,          # 净利润率
                    "asset_turnover": 0.5,              # 总资产周转率
                    "equity_multiplier": 2.5,             # 权益乘数
                    "current_ratio": 1.5,               # 流动比率
                    "debt_to_equity": 1.5                 # 负债权益比
                }
            }
            
            # 根据年份调整数据，模拟增长趋势
            growth_rate = 1.05 if year >= 2022 else 1.0
            for section in ["income_statement", "balance_sheet", "cash_flow"]:
                for key, value in mock_data[section].items():
                    if isinstance(value, (int, float)) and key != "eps":
                        mock_data[section][key] = value * growth_rate
            
            # 缓存数据
            self._set_cache(stock_code, "annual", year, 0, mock_data)
            
            return mock_data
            
        except Exception as e:
            logger.error(f"获取年报数据失败 {stock_code} {year}: {e}")
            return None
    
    def _get_quarterly_report(self, stock_code: str, year: int, quarter: int) -> Optional[Dict]:
        """获取季度报告数据"""
        # 检查缓存
        cached_data = self._get_cache(stock_code, "quarterly", year, quarter)
        if cached_data:
            return cached_data
        
        try:
            # 模拟季度数据（为简化，使用年度数据的一定比例）
            quarterly_ratio = 0.25 if quarter <= 2 else 0.3
            
            annual_data = self._get_annual_report(stock_code, year)
            if not annual_data:
                return None
            
            quarterly_data = {
                "year": year,
                "quarter": quarter,
                "report_type": "quarterly",
                "income_statement": {},
                "balance_sheet": {},
                "cash_flow": {}
            }
            
            # 按比例调整季度数据
            for section in ["income_statement", "balance_sheet", "cash_flow"]:
                if section in annual_data:
                    quarterly_data[section] = {}
                    for key, value in annual_data[section].items():
                        if isinstance(value, (int, float)):
                            quarterly_data[section][key] = value * quarterly_ratio
                        else:
                            quarterly_data[section][key] = value
            
            # 缓存数据
            self._set_cache(stock_code, "quarterly", year, quarter, quarterly_data)
            
            return quarterly_data
            
        except Exception as e:
            logger.error(f"获取季报数据失败 {stock_code} {year}Q{quarter}: {e}")
            return None
    
    def get_multiple_stocks_data(self, stock_codes: List[str], years: int = 3) -> Dict:
        """获取多个股票的财务数据"""
        results = {}
        
        for stock_code in stock_codes:
            try:
                data = self.get_financial_data(stock_code, years)
                results[stock_code] = data
            except Exception as e:
                logger.error(f"采集股票数据失败 {stock_code}: {e}")
                results[stock_code] = None
        
        return results


if __name__ == "__main__":
    # 测试数据采集功能
    collector = StockDataCollector()
    
    # 测试股票搜索
    print("测试股票搜索:")
    results = collector.search_stock("银行")
    for stock in results:
        print(f"代码: {stock['code']}, 名称: {stock['name']}, 市场: {stock['market']}")
    
    # 测试财务数据采集
    print("\n测试财务数据采集:")
    stock_code = "000001"  # 平安银行
    data = collector.get_financial_data(stock_code, years=2)
    
    if data and "annual_reports" in data:
        print(f"成功采集 {stock_code} 的财务数据")
        for year, report in data["annual_reports"].items():
            print(f"{year}年: ROE = {report.get('key_ratios', {}).get('roe', 'N/A')}%")