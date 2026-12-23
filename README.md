# 个人投资研究中心（A股版）

一个基于 Python + Streamlit + AkShare 的个人 A 股研究工作台。第一版重点是行情观察与研究基础设施，不提供自动交易功能。

## 功能
- 市场总览：主要指数快照、个股上涨/下跌家数、个股行情列表
- 行业热度：行业行情快照、涨跌幅排序
- 个股研究：日线历史行情、区间收益、最大回撤
- 自选观察：SQLite 本地保存自选股
- 数据缓存：Streamlit 缓存降低重复请求

## 本地运行

建议 Python 3.10 或 3.11。

```bash
git clone <你的仓库地址>
cd personal-investment-research
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 Streamlit 输出的本地地址（通常为 http://localhost:8501）。

## 上传 GitHub

1. 在 GitHub 新建仓库，建议先设为 **Private**。
2. 解压项目压缩包。
3. 在项目目录执行：

```bash
git init
git add .
git commit -m "Initial A-share research dashboard"
git branch -M main
git remote add origin https://github.com/<用户名>/<仓库名>.git
git push -u origin main
```

## 数据源与口径
- 通过 AkShare 调用公开数据接口；上游接口、字段、频率可能变化。
- 本项目对行情接口异常采用空数据处理，不以模拟数据冒充真实行情。
- 个股历史行情当前使用前复权日线（qfq）。跨股票比较、分红处理和长期收益核算时，应明确复权口径。
- 指数快照筛选字段可能因 AkShare 版本或上游返回格式变化而需要调整。
- 行业数据是行情快照，不等于基本面景气度或估值判断。

## 研究边界
仅供个人学习、研究和数据整理，不构成投资建议。不要将券商账号、交易密码、API 密钥或其他敏感信息提交到 GitHub。公开部署前应检查数据源服务条款、访问限制及应用安全配置。

## 下一步路线
1. 增加稳定的数据源适配层、数据落库和交易日校验。
2. 建立用户定义的 AI 算力产业链行业映射及历史热度序列。
3. 增加估值分位、成交额占比、融资余额等可追溯指标。
4. 增加研究笔记、事件日历和组合风险分析。
