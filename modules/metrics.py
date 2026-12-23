import pandas as pd

def _find_col(df, candidates):
    for c in candidates:
        if c in df.columns: return c
    return None

def market_breadth(stocks):
    col = _find_col(stocks, ["涨跌幅","涨跌幅(%)","pct_change"])
    if col is None: return {"up":0,"down":0,"flat":0,"total":len(stocks)}
    values = pd.to_numeric(stocks[col], errors="coerce").dropna()
    return {"up":int((values>0).sum()),"down":int((values<0).sum()),
            "flat":int((values==0).sum()),"total":int(values.size)}

def calc_returns(close):
    s = pd.to_numeric(pd.Series(close), errors="coerce").dropna()
    if len(s)<2: return {"total":0.0,"max_drawdown":0.0}
    total = (s.iloc[-1]/s.iloc[0]-1)*100
    dd = (s/s.cummax()-1)*100
    return {"total":float(total),"max_drawdown":float(dd.min())}

def normalize_prices(df, date_col="日期", price_col="收盘"):
    out = df[[date_col,price_col]].copy()
    out[price_col] = pd.to_numeric(out[price_col], errors="coerce")
    out["归一化走势"] = out[price_col]/out[price_col].dropna().iloc[0]*100
    return out
