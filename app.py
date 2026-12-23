import streamlit as st
import pandas as pd
from datetime import date, timedelta
from modules.data_service import DataService
from modules.db import Database
from modules.metrics import market_breadth, calc_returns, normalize_prices

st.set_page_config(page_title="个人投资研究中心", page_icon="📈", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: rgba(120,130,150,.08); padding: 14px; border-radius: 10px;}
.small-note {color: #8b93a1; font-size: .85rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_db():
    return Database()

@st.cache_data(ttl=900, show_spinner=False)
def load_market():
    return DataService().market_overview()

@st.cache_data(ttl=1800, show_spinner=False)
def load_sectors():
    return DataService().industry_overview()

@st.cache_data(ttl=900, show_spinner=False)
def load_stock(code, start, end):
    return DataService().stock_history(code, start, end)

db = get_db()
st.title("📈 个人投资研究中心")
st.caption(f"A股市场 · 研究工作台 · 数据日期以各数据源实际返回为准 · {date.today().isoformat()}")

with st.sidebar:
    st.header("研究导航")
    page = st.radio("模块", ["市场总览", "行业热度", "个股研究", "自选观察", "研究说明"])
    st.divider()
    st.caption("数据源：AkShare（公开数据接口）")
    if st.button("清除缓存并刷新", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

if page == "市场总览":
    st.subheader("市场概况")
    with st.spinner("正在获取市场数据…"):
        data = load_market()
    indices = data.get("indices", pd.DataFrame())
    stocks = data.get("stocks", pd.DataFrame())
    if not indices.empty:
        cols = st.columns(min(4, len(indices)))
        for i, (_, row) in enumerate(indices.head(4).iterrows()):
            with cols[i]:
                name = row.get("名称", row.get("name", "指数"))
                value = row.get("最新价", row.get("close", None))
                change = row.get("涨跌幅", row.get("pct_change", None))
                st.metric(str(name), f"{value:,.2f}" if pd.notna(value) else "—",
                          f"{change:+.2f}%" if pd.notna(change) else None)
    else:
        st.info("暂时无法取得指数行情。可查看下方演示数据或稍后刷新。")
    if not stocks.empty:
        breadth = market_breadth(stocks)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("上涨家数", f"{breadth['up']:,}")
        c2.metric("下跌家数", f"{breadth['down']:,}")
        c3.metric("平盘家数", f"{breadth['flat']:,}")
        c4.metric("样本数", f"{breadth['total']:,}")
        st.subheader("市场涨跌分布")
        st.bar_chart(pd.DataFrame({"家数":[breadth["up"],breadth["flat"],breadth["down"]]},
                                  index=["上涨","平盘","下跌"]))
        st.subheader("个股行情快照")
        preferred = [c for c in ["代码","名称","最新价","涨跌幅","成交额","换手率"] if c in stocks.columns]
        st.dataframe(stocks[preferred].head(30), use_container_width=True, hide_index=True)
    st.caption("提示：市场总览展示数据源可提供的快照，不代表实时逐笔行情。")

elif page == "行业热度":
    st.subheader("申万/市场行业观察")
    st.write("按行业当日涨跌幅、成交额等可用字段排序。热度分是用于横向观察的简化指标，不是预测信号。")
    with st.spinner("正在获取行业数据…"):
        sectors = load_sectors()
    if sectors.empty:
        st.warning("当前行业数据源不可用。请稍后刷新，或检查网络与数据接口。")
    else:
        sort_col = "涨跌幅" if "涨跌幅" in sectors.columns else sectors.columns[-1]
        view = sectors.sort_values(sort_col, ascending=False) if sort_col in sectors.columns else sectors
        st.dataframe(view, use_container_width=True, hide_index=True)
        if "涨跌幅" in sectors.columns:
            st.subheader("行业涨跌幅")
            chart = sectors.set_index("板块名称")["涨跌幅"].sort_values()
            st.bar_chart(chart)
    st.caption("行业热度暂以可核验的行情快照为基础。后续可接入历史成交额、估值分位和融资数据，形成多因子评分。")

elif page == "个股研究":
    st.subheader("个股历史行情")
    code = st.text_input("输入A股代码", value="600519", max_chars=6, help="例如：600519、000001、300750")
    period = st.selectbox("观察区间", ["近3个月","近6个月","近1年","近3年"], index=2)
    days = {"近3个月":92,"近6个月":183,"近1年":365,"近3年":1095}[period]
    end = date.today()
    start = end - timedelta(days=days)
    if st.button("查询行情", type="primary"):
        with st.spinner("正在查询历史行情…"):
            hist = load_stock(code.strip(), start.isoformat(), end.isoformat())
        if hist.empty:
            st.error("未取得该股票历史行情。请确认代码有效，或稍后重试。")
        else:
            st.session_state["stock_hist"] = hist
            st.session_state["stock_code"] = code
    hist = st.session_state.get("stock_hist", pd.DataFrame())
    if not hist.empty:
        st.line_chart(hist.set_index("日期")["收盘"])
        ret = calc_returns(hist["收盘"])
        a,b,c = st.columns(3)
        a.metric("区间涨跌幅", f"{ret['total']:+.2f}%")
        b.metric("区间最大回撤", f"{ret['max_drawdown']:.2f}%")
        c.metric("最新收盘价", f"{hist['收盘'].iloc[-1]:.2f}")
        st.dataframe(hist.tail(20), use_container_width=True, hide_index=True)

elif page == "自选观察":
    st.subheader("我的自选股")
    with st.form("add_watch"):
        c1,c2 = st.columns([1,2])
        code = c1.text_input("股票代码", max_chars=6, placeholder="例如 600519")
        name = c2.text_input("股票名称（选填）", placeholder="例如 贵州茅台")
        submitted = st.form_submit_button("加入自选")
    if submitted:
        if code.strip().isdigit() and len(code.strip()) == 6:
            db.add_watchlist(code.strip(), name.strip())
            st.success("已加入自选列表")
        else:
            st.error("请输入6位A股代码")
    watch = db.get_watchlist()
    if watch:
        st.dataframe(pd.DataFrame(watch), use_container_width=True, hide_index=True)
        remove_code = st.selectbox("移除股票", [""] + [x["code"] for x in watch])
        if st.button("移除所选") and remove_code:
            db.remove_watchlist(remove_code)
            st.rerun()
    else:
        st.info("自选列表为空，可添加你持续跟踪的股票。")

else:
    st.subheader("项目说明与数据口径")
    st.markdown("""
### 当前版本包含
- A股主要指数快照（数据源可用时展示）
- 全市场个股涨跌家数统计
- 行业行情快照与涨跌幅排序
- 个股历史日线、区间收益和最大回撤
- 本地自选股列表（SQLite 保存）

### 数据说明
本项目通过 AkShare 获取公开市场数据。接口可用性、字段名称、更新频率受上游网站及网络环境影响。页面无法获取数据时不会伪造实时行情。不同接口的复权口径、交易日和更新时间可能不同，正式研究前应核对原始来源。

### 研究边界
本工具用于个人研究、数据整理与历史观察，不构成投资建议。行情快照不等于实时行情；行业涨跌幅不等于行业景气度；历史表现不代表未来收益。
""")
    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")

st.divider()
st.markdown('<div class="small-note">个人投资研究中心 · 本地运行版本 · 请勿将 API 密钥、账户密码或个人敏感信息提交到公开仓库。</div>', unsafe_allow_html=True)
