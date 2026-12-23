import pandas as pd

class DataService:
    """AkShare adapter. Fail gracefully when upstream endpoints change or are unavailable."""
    def __init__(self):
        try:
            import akshare as ak
            self.ak = ak
        except Exception:
            self.ak = None

    def market_overview(self):
        if self.ak is None:
            return {"indices": pd.DataFrame(), "stocks": pd.DataFrame()}
        indices, stocks = pd.DataFrame(), pd.DataFrame()
        try:
            raw = self.ak.stock_zh_index_spot_sina()
            if raw is not None and not raw.empty:
                # Sina index spot commonly includes symbol/name/最新价/涨跌幅
                indices = raw[raw.iloc[:, 0].astype(str).str.contains(r"sh000001|sz399001|sz399006", case=False, regex=True)].copy()
                indices.columns = [str(c) for c in indices.columns]
                rename = {}
                for c in indices.columns:
                    if c.lower() in ("symbol",): rename[c] = "代码"
                    if c.lower() in ("name",): rename[c] = "名称"
                indices = indices.rename(columns=rename)
        except Exception:
            pass
        try:
            stocks = self.ak.stock_zh_a_spot_em()
            if stocks is not None:
                stocks.columns = [str(c) for c in stocks.columns]
        except Exception:
            pass
        return {"indices": indices, "stocks": stocks}

    def industry_overview(self):
        if self.ak is None:
            return pd.DataFrame()
        try:
            df = self.ak.stock_board_industry_name_em()
            if df is None: return pd.DataFrame()
            df = df.copy()
            # Normalize common Eastmoney field labels while retaining source fields.
            rename = {}
            for c in df.columns:
                if "板块名称" in str(c): rename[c] = "板块名称"
                elif "涨跌幅" in str(c): rename[c] = "涨跌幅"
                elif "总市值" in str(c): rename[c] = "总市值"
                elif "成交额" in str(c): rename[c] = "成交额"
            return df.rename(columns=rename)
        except Exception:
            return pd.DataFrame()

    def stock_history(self, code, start, end):
        if self.ak is None or not (str(code).isdigit() and len(str(code)) == 6):
            return pd.DataFrame()
        try:
            df = self.ak.stock_zh_a_hist(symbol=str(code), period="daily",
                                         start_date=start.replace("-",""),
                                         end_date=end.replace("-",""), adjust="qfq")
            if df is None or df.empty: return pd.DataFrame()
            df = df.rename(columns={"日期":"日期","收盘":"收盘","开盘":"开盘","最高":"最高","最低":"最低",
                                    "成交量":"成交量","成交额":"成交额","涨跌幅":"涨跌幅"})
            df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
            df["收盘"] = pd.to_numeric(df["收盘"], errors="coerce")
            return df.dropna(subset=["日期","收盘"]).sort_values("日期")
        except Exception:
            return pd.DataFrame()
