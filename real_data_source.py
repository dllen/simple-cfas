#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实财报数据源适配器（可选）
基于 akshare 获取A股上市公司真实财务数据。

设计原则：
- akshare 未安装、导入失败、网络超时或字段缺失时，一律返回 None，
  由上层（StockDataCollector）回退到内置模拟数据，保证系统始终可用。
- 支持注入 akshare 模块（ak_module 参数），便于离线单元测试。
"""

import logging
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Optional

from config import REAL_DATA_CONFIG

logger = logging.getLogger(__name__)

# 财务摘要（stock_financial_abstract）中可能出现的字段名
_REVENUE_KEYS = ["营业总收入", "营业收入"]
_NET_PROFIT_KEYS = ["净利润", "归属于母公司股东的净利润"]
_TOTAL_ASSETS_KEYS = ["资产总计", "总资产"]
_EQUITY_KEYS = ["归属于母公司股东权益合计", "所有者权益合计", "股东权益合计"]


def _to_float(value) -> Optional[float]:
    """把 akshare 返回的字符串/数值安全转换为 float"""
    if value is None:
        return None
    try:
        text = str(value).replace(",", "").replace("，", "").strip()
        if text in ("", "--", "None", "nan", "NaN"):
            return None
        return float(text)
    except (TypeError, ValueError):
        return None


def _pick(df_row_getter, keys):
    """按候选字段名顺序取第一个非空值"""
    for key in keys:
        value = df_row_getter(key)
        number = _to_float(value)
        if number is not None:
            return number
    return None


class AkshareAdapter:
    """akshare 真实数据适配器"""

    def __init__(self, ak_module=None, timeout_seconds: Optional[int] = None):
        self._ak = ak_module
        self.timeout_seconds = timeout_seconds or REAL_DATA_CONFIG.get("timeout_seconds", 15)
        self._import_failed = False

    @property
    def ak(self):
        """惰性导入 akshare，失败后不再重试"""
        if self._ak is None and not self._import_failed:
            try:
                import akshare as ak  # type: ignore

                self._ak = ak
            except Exception as exc:  # ImportError 或依赖问题
                logger.warning("akshare 不可用，使用模拟数据: %s", exc)
                self._import_failed = True
        return self._ak

    def available(self) -> bool:
        if os.environ.get("DUPONT_REAL_DATA", "") == "0":
            return False
        if not REAL_DATA_CONFIG.get("enabled", True):
            return False
        return self.ak is not None

    def fetch_annual_report(self, stock_code: str, year: int) -> Optional[Dict]:
        """获取指定年度真实财报，失败返回 None（带超时保护）"""
        if not self.available():
            return None
        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(self._fetch, stock_code, year)
                return future.result(timeout=self.timeout_seconds)
        except Exception as exc:
            logger.warning("真实数据获取失败 %s %s: %s", stock_code, year, exc)
            return None

    def _fetch(self, stock_code: str, year: int) -> Optional[Dict]:
        ak = self.ak
        if ak is None:
            return None

        abstract = self._fetch_abstract(ak, stock_code, year)
        if abstract:
            return abstract

        indicators = self._fetch_indicators(ak, stock_code, year)
        if indicators:
            return indicators
        return None

    # ------------------------------------------------------------------
    # 数据源1：财务摘要（真实绝对值）
    # ------------------------------------------------------------------
    def _fetch_abstract(self, ak, stock_code: str, year: int) -> Optional[Dict]:
        try:
            df = ak.stock_financial_abstract(symbol=stock_code)
        except Exception as exc:
            logger.debug("stock_financial_abstract 失败: %s", exc)
            return None
        if df is None or len(df) == 0:
            return None

        date_col = f"{year}1231"
        if date_col not in df.columns:
            return None

        indicator_col = "指标" if "指标" in df.columns else None
        if indicator_col is None:
            return None

        entries = []
        for _, row in df.iterrows():
            entries.append((str(row.get(indicator_col, "")).strip(), row.get(date_col)))

        def find(candidates, fuzzy=False):
            """按候选名取第一个可解析的数值；fuzzy 时用包含匹配"""
            for cand in candidates:
                for name, value in entries:
                    hit = (cand in name) if fuzzy else (name == cand)
                    if hit:
                        number = _to_float(value)
                        if number is not None:
                            return number
            return None

        revenue = find(["营业总收入", "营业收入"])
        net_profit = find(["净利润"])
        equity = find(["股东权益"], fuzzy=True)  # 股东权益合计(净资产)
        equity_multiplier = find(["权益乘数"])
        debt_ratio = find(["资产负债率"])

        if revenue is None or net_profit is None or equity is None or equity <= 0:
            return None

        # 摘要中没有资产总计：优先用 权益乘数 反推，其次用 资产负债率
        total_assets = None
        if equity_multiplier is not None and equity_multiplier > 1:
            total_assets = equity * equity_multiplier
        elif debt_ratio is not None and debt_ratio < 100:
            total_assets = equity / (1 - debt_ratio / 100)
        if total_assets is None or total_assets <= 0:
            return None

        return self._build_report(stock_code, year, revenue, net_profit, total_assets, equity)

    # ------------------------------------------------------------------
    # 数据源2：财务分析指标（真实比率，反推绝对值）
    # ------------------------------------------------------------------
    def _fetch_indicators(self, ak, stock_code: str, year: int) -> Optional[Dict]:
        try:
            df = ak.stock_financial_analysis_indicator(symbol=stock_code, start_year=str(year))
        except Exception as exc:
            logger.debug("stock_financial_analysis_indicator 失败: %s", exc)
            return None
        if df is None or len(df) == 0:
            return None

        date_col = "日期" if "日期" in df.columns else None
        if date_col is None:
            return None

        rows = df[df[date_col].astype(str).str.startswith(str(year))]
        annual_rows = rows[rows[date_col].astype(str).str.contains("1231")]
        chosen = annual_rows if len(annual_rows) else rows
        if len(chosen) == 0:
            return None
        row = chosen.iloc[-1]

        def getter(key):
            for column in chosen.columns:
                if key in str(column):
                    return row[column]
            return None

        net_profit_margin = _pick(getter, ["销售净利率"])
        asset_turnover = _pick(getter, ["总资产周转率"])
        equity_multiplier = _pick(getter, ["权益乘数"])

        if not all(v is not None and v > 0 for v in (net_profit_margin, asset_turnover, equity_multiplier)):
            return None

        # 以 1 亿元营收为基准反推绝对值，保证杜邦分解与真实比率完全一致
        revenue = 1e8
        net_profit = revenue * net_profit_margin / 100
        total_assets = revenue / asset_turnover
        equity = total_assets / equity_multiplier

        report = self._build_report(stock_code, year, revenue, net_profit, total_assets, equity)
        if report is None:
            return None
        report["data_source"] = "akshare_indicators"
        report["data_note"] = "绝对值由真实财务比率反推（基准营收1亿元），比率真实有效"
        return report

    # ------------------------------------------------------------------
    def _build_report(
        self,
        stock_code: str,
        year: int,
        revenue: float,
        net_profit: float,
        total_assets: float,
        equity: float,
    ) -> Optional[Dict]:
        """构造与模拟数据一致的财报结构"""
        try:
            total_liabilities = max(total_assets - equity, 0.0)
            # 仅包含已知字段；缺失字段直接省略，下游 .get(key, 0) 会安全取 0
            return {
                "year": year,
                "quarter": 0,
                "report_type": "annual",
                "data_source": "akshare",
                "income_statement": {
                    "operating_revenue": revenue,
                    "net_profit": net_profit,
                },
                "balance_sheet": {
                    "total_assets": total_assets,
                    "total_liabilities": total_liabilities,
                    "shareholders_equity": equity,
                },
                "cash_flow": {},
                "key_ratios": {},
            }
        except Exception as exc:
            logger.warning("构造财报失败 %s %s: %s", stock_code, year, exc)
            return None
