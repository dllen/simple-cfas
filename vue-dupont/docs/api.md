# API 文档

前端通过 `/api/v1` 调用后端（开发模式经 Vite 代理转发到 `http://127.0.0.1:8000`）。

## 后端 REST 接口（api_server.py）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/health` | 健康检查 |
| POST | `/api/v1/dupont/calc` | 杜邦三因素分解，入参 `DupontInput`，返回 `DupontResult` |
| GET | `/api/v1/company/search?q=` | 股票代码/名称搜索（在线接口 + 内置列表兜底） |
| GET | `/api/v1/company/{code}/financials?years=3` | 公司财报杜邦分析序列（真实数据优先，回退模拟数据） |
| POST | `/api/v1/reports/export?format=pdf\|excel` | 基于当前计算输入导出 PDF/Excel 报告 |

`financials` 响应中的 `dataSource` 标识数据来源：
- `akshare` / `akshare_indicators`：真实财报数据
- `simulated`：内置模拟数据（akshare 未安装或网络不可用时）

## 前端服务层（src/services/api.ts）

- `calculateDupontRemote(input)`：远程计算，失败时回退本地 `calculateDupont`
- `searchCompanies(q)`：公司搜索，失败返回空数组
- `getCompanyFinancials(code, years)`：财报序列，失败返回 `null`
- `exportReport(payload)`：报告导出 Blob，失败时回退为 JSON Blob
