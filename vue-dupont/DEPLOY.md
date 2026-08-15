# 部署指南

## 开发模式（前后端分离）

1. 启动后端 API（项目根目录）：

   ```bash
   .venv/bin/python api_server.py --port 8000
   ```

2. 启动前端开发服务器（vue-dupont 目录）：

   ```bash
   npm i
   npm run dev
   ```

   Vite 已配置代理：`/api` → `http://127.0.0.1:8000`。

## 生产模式（单进程）

```bash
cd vue-dupont && npm run build && cd ..
.venv/bin/python api_server.py --host 0.0.0.0 --port 8000
```

构建产物 `vue-dupont/dist` 由 FastAPI 直接托管，浏览器访问 `http://localhost:8000` 即可。
后端不可用时前端自动降级为纯浏览器端计算（无公司搜索/报告导出）。

## 常用命令

- 单元测试：`npm test`（vitest）
- 构建：`npm run build`
- E2E（可选）：`npm run cy:run`
