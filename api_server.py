#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
杜邦分析 Web API 服务
基于 FastAPI，为 vue-dupont 前端提供 REST API，复用现有分析引擎。

端点（与 vue-dupont/src/services/api.ts 对齐）：
- GET  /api/v1/health                     健康检查
- POST /api/v1/dupont/calc                杜邦三因素分解计算
- GET  /api/v1/company/search?q=          公司/股票代码搜索
- GET  /api/v1/company/{code}/financials  公司财报杜邦分析序列
- POST /api/v1/reports/export?format=pdf  导出 PDF/Excel 分析报告

运行：
    .venv/bin/python api_server.py --port 8000
"""

import argparse
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from data_collector import StockDataCollector
from dupont_analyzer import DupontAnalyzer
from financial_processor import FinancialDataProcessor
from report_generator import ReportGenerator

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("api_server")

app = FastAPI(
    title="杜邦分析系统 API",
    description="A股上市公司杜邦财务分析服务",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

collector = StockDataCollector()
processor = FinancialDataProcessor()
analyzer = DupontAnalyzer()
report_generator = ReportGenerator()


def _to_camel(key: str) -> str:
    parts = key.split("_")
    return parts[0] + "".join(w.title() for w in parts[1:])


class DupontCalcRequest(BaseModel):
    """杜邦计算入参，字段名与前端 DupontInput 保持一致"""

    model_config = ConfigDict(populate_by_name=True)

    operating_revenue: float = Field(0.0, alias="operatingRevenue")
    net_profit: float = Field(0.0, alias="netProfit")
    total_assets: float = Field(0.0, alias="totalAssets")
    shareholders_equity: float = Field(0.0, alias="shareholdersEquity")


class ExportPayload(BaseModel):
    """报告导出入参：前端当前计算的输入与结果"""

    model_config = ConfigDict(populate_by_name=True)

    input: DupontCalcRequest = Field(alias="input")
    result: Optional[dict] = None


def calc_dupont(req: DupontCalcRequest) -> dict:
    """杜邦三因素分解，口径与前端 utils/dupont.ts 完全一致"""
    safe_div = lambda a, b: 0.0 if b == 0 else a / b

    net_profit_margin = safe_div(req.net_profit, req.operating_revenue) * 100
    asset_turnover = safe_div(req.operating_revenue, req.total_assets)
    equity_multiplier = safe_div(req.total_assets, req.shareholders_equity)
    roe = net_profit_margin * asset_turnover * equity_multiplier
    roa = safe_div(req.net_profit, req.total_assets) * 100

    return {
        "components": {
            "netProfitMargin": net_profit_margin,
            "assetTurnover": asset_turnover,
            "equityMultiplier": equity_multiplier,
        },
        "roe": roe,
        "roa": roa,
    }


@app.get("/api/v1/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.now().isoformat()}


@app.post("/api/v1/dupont/calc")
def dupont_calc(req: DupontCalcRequest) -> dict:
    return calc_dupont(req)


@app.get("/api/v1/company/search")
def company_search(q: str = Query("", description="股票代码或名称关键词")) -> List[dict]:
    if not q.strip():
        return []
    return collector.search_stock(q.strip())


@app.get("/api/v1/company/{code}/financials")
def company_financials(code: str, years: int = Query(3, ge=1, le=10)) -> dict:
    """拉取公司财报并执行杜邦分析，返回按年序列"""
    code = code.strip().zfill(6)
    try:
        raw = collector.get_financial_data(code, years=years)
        processed = processor.process_financial_data(raw)
        analysis = analyzer.perform_dupont_analysis(processed)
    except Exception as exc:
        logger.exception("分析失败: %s", code)
        raise HTTPException(status_code=500, detail=f"分析失败: {exc}") from exc

    decomposition = analysis.get("dupont_decomposition", {})
    if not decomposition:
        raise HTTPException(status_code=404, detail=f"未获取到 {code} 的财报数据")

    matches = [s for s in collector.search_stock(code) if s.get("code") == code]
    company_name = matches[0]["name"] if matches else code

    annual_reports = raw.get("annual_reports", {})
    latest_year = max(annual_reports.keys()) if annual_reports else None
    data_source = "simulated"
    if latest_year:
        data_source = annual_reports[latest_year].get("data_source") or "simulated"

    series = []
    for year in sorted(decomposition.keys()):
        item = decomposition[year]
        components = item.get("dupont_components", {})
        original = item.get("original_data", {})
        series.append(
            {
                "year": int(year) if str(year).isdigit() else year,
                "operatingRevenue": original.get("operating_revenue", 0),
                "netProfit": original.get("net_profit", 0),
                "totalAssets": original.get("total_assets", 0),
                "shareholdersEquity": original.get("shareholders_equity", 0),
                "netProfitMargin": components.get("net_profit_margin", 0),
                "assetTurnover": components.get("asset_turnover", 0),
                "equityMultiplier": components.get("equity_multiplier", 0),
                "roe": components.get("roe", 0),
                "roa": components.get("roa", 0),
            }
        )

    return {
        "stockCode": code,
        "companyName": company_name,
        "analysisDate": analysis.get("analysis_date"),
        "dataSource": data_source,
        "series": series,
        "improvementSuggestions": analysis.get("improvement_suggestions", []),
    }


@app.post("/api/v1/reports/export")
def export_report(payload: ExportPayload, format: str = Query("pdf", pattern="^(pdf|excel)$")) -> FileResponse:
    """基于前端当前输入生成 PDF/Excel 分析报告"""
    req = payload.input
    current_year = datetime.now().year

    processed = {
        "stock_code": "CUSTOM",
        "annual_data": {
            str(current_year): {
                "year": current_year,
                "income_statement": {
                    "operating_revenue": req.operating_revenue,
                    "net_profit": req.net_profit,
                },
                "balance_sheet": {
                    "total_assets": req.total_assets,
                    "shareholders_equity": req.shareholders_equity,
                },
                "cash_flow": {},
                "key_ratios": {},
            }
        },
    }

    try:
        analysis = analyzer.perform_dupont_analysis(processed)
        ext = "pdf" if format == "pdf" else "xlsx"
        report_path = report_generator.generate_comprehensive_report([analysis], output_format=format)
    except Exception as exc:
        logger.exception("报告生成失败")
        raise HTTPException(status_code=500, detail=f"报告生成失败: {exc}") from exc

    filename = f"dupont_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}"
    return FileResponse(report_path, filename=filename, media_type="application/octet-stream")


# 生产模式：若前端已构建，则直接托管 vue-dupont/dist
_DIST_DIR = Path(__file__).parent / "vue-dupont" / "dist"
if _DIST_DIR.is_dir():
    if (_DIST_DIR / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=_DIST_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa_fallback(full_path: str) -> FileResponse:
        candidate = _DIST_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_DIST_DIR / "index.html")


def main() -> None:
    parser = argparse.ArgumentParser(description="杜邦分析 Web API 服务")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true", help="开发模式热重载")
    args = parser.parse_args()

    import uvicorn

    uvicorn.run("api_server:app" if args.reload else app, host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
