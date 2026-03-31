#!/usr/bin/env python3
"""
美伊局势投资导航 - 数据获取脚本
获取原油、铝、尿素、汇率等关键数据

Usage: python3 fetch_geopolitical_data.py [--date YYYY-MM-DD]
"""

import sys, json, argparse, warnings
from datetime import datetime
warnings.filterwarnings("ignore")

def fetch_data():
    """获取地缘投资相关数据"""
    result = {
        "fetch_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "oil": {},
        "aluminum": {},
        "urea": {},
        "fx": {},
        "shipping": {},
    }
    
    try:
        import akshare as ak
    except ImportError:
        result["error"] = "akshare 未安装，请运行: pip install akshare"
        return result
    
    # 1. 原油 - SC原油（上海原油期货）
    print("[数据获取] 原油...", file=sys.stderr)
    try:
        df = ak.futures_main_sina(symbol="SC0", start_date="20260101")
        if df is not None and not df.empty:
            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) > 1 else latest
            result["oil"] = {
                "sc_price": float(latest.get("收盘价", latest.get("close", 0))),
                "sc_change": float(latest.get("收盘价", latest.get("close", 0))) - float(prev.get("收盘价", prev.get("close", 0))),
                "sc_change_pct": ((float(latest.get("收盘价", latest.get("close", 0))) - float(prev.get("收盘价", prev.get("close", 0)))) / float(prev.get("收盘价", prev.get("close", 1))) * 100),
                "unit": "元/桶",
            }
    except Exception as e:
        result["oil"]["error"] = str(e)
    
    # 2. 沪铝期货
    print("[数据获取] 沪铝...", file=sys.stderr)
    try:
        df = ak.futures_main_sina(symbol="AL0", start_date="20260101")
        if df is not None and not df.empty:
            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) > 1 else latest
            result["aluminum"] = {
                "shfe_price": float(latest.get("收盘价", latest.get("close", 0))),
                "shfe_change_pct": ((float(latest.get("收盘价", latest.get("close", 0))) - float(prev.get("收盘价", prev.get("close", 0)))) / float(prev.get("收盘价", prev.get("close", 1))) * 100),
                "unit": "元/吨",
            }
        # 铝行业板块
        try:
            df_sector = ak.stock_board_industry_name_em()
            al_sector = df_sector[df_sector['板块名称'].str.contains('铝', na=False)]
            if not al_sector.empty:
                result["aluminum"]["sector_change"] = float(al_sector.iloc[0]['涨跌幅'])
        except:
            pass
    except Exception as e:
        result["aluminum"]["error"] = str(e)
    
    # 3. 尿素期货
    print("[数据获取] 尿素...", file=sys.stderr)
    try:
        df = ak.futures_main_sina(symbol="UR0", start_date="20260101")
        if df is not None and not df.empty:
            latest = df.iloc[-1]
            prev = df.iloc[-2] if len(df) > 1 else latest
            result["urea"] = {
                "price": float(latest.get("收盘价", latest.get("close", 0))),
                "change_pct": ((float(latest.get("收盘价", latest.get("close", 0))) - float(prev.get("收盘价", prev.get("close", 0)))) / float(prev.get("收盘价", prev.get("close", 1))) * 100),
                "unit": "元/吨",
            }
    except Exception as e:
        result["urea"]["error"] = str(e)
    
    # 4. 汇率 - 美元人民币
    print("[数据获取] 汇率...", file=sys.stderr)
    try:
        df = ak.fx_spot_quote(symbol="USDCNY")
        if df is not None and not df.empty:
            row = df.iloc[0]
            result["fx"]["usdcny"] = float(row.get("最新价", row.get("close", 7.2)))
    except Exception as e:
        # 备用：人民币汇率中间价
        try:
            df = ak.fx_spot_quote(symbol="CNYUSD")
            result["fx"]["usdcny"] = float(df.iloc[0].get("最新价", 7.2))
        except:
            result["fx"]["usdcny"] = 7.24  # 默认值
            result["fx"]["note"] = "使用默认汇率"
    
    # 美元指数（需要其他数据源）
    result["fx"]["dxy"] = 104.0  # 默认值，需要实时数据时从其他API获取
    result["fx"]["dxy_note"] = "美元指数需从外部API获取"
    
    # 5. 航运指数
    print("[数据获取] 航运...", file=sys.stderr)
    try:
        # BDI 波罗的海干散货指数
        df = ak.bdi_index()
        if df is not None and not df.empty:
            latest = df.iloc[-1]
            result["shipping"]["bdi"] = float(latest.get("bdi", latest.get("指数", 1500)))
    except Exception as e:
        result["shipping"]["bdi"] = 1500
        result["shipping"]["bdi_note"] = "使用默认BDI"
    
    return result


def main():
    parser = argparse.ArgumentParser(description="美伊局势投资数据获取")
    parser.add_argument("--date", "-d", default=None, help="日期 YYYY-MM-DD")
    parser.add_argument("--format", "-f", choices=["json", "text"], default="json")
    args = parser.parse_args()
    
    data = fetch_data()
    
    if args.format == "json":
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("\n=== 美伊局势投资数据 ===")
        print(f"获取时间: {data.get('fetch_time')}")
        print(f"\n原油 SC: {data.get('oil', {}).get('sc_price', 'N/A')} 元/桶")
        print(f"沪铝: {data.get('aluminum', {}).get('shfe_price', 'N/A')} 元/吨")
        print(f"尿素: {data.get('urea', {}).get('price', 'N/A')} 元/吨")
        print(f"美元/人民币: {data.get('fx', {}).get('usdcny', 'N/A')}")
        print(f"BDI: {data.get('shipping', {}).get('bdi', 'N/A')}")


if __name__ == "__main__":
    main()
