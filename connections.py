import os
import json
import urllib.request
import urllib.parse

def request(url, headers=None, data=None):
    req=urllib.request.Request(url,headers=headers or {},data=data)
    with urllib.request.urlopen(req,timeout=20) as response:
        return json.load(response)

def candles(granularity="M5", count=100):
    query=urllib.parse.urlencode({"granularity":granularity,"count":count,"price":"M"})
    result=request("https://api-fxpractice.oanda.com/v3/instruments/EUR_USD/candles?"+query,{"Authorization":"Bearer "+os.environ["OANDA_API_TOKEN"]})
    return [{"time":c["time"],"open":float(c["mid"]["o"]),"high":float(c["mid"]["h"]),"low":float(c["mid"]["l"]),"close":float(c["mid"]["c"])} for c in result["candles"] if c["complete"]]

def telegram(method, data=None):
    url="https://api.telegram.org/bot"+os.environ["TELEGRAM_BOT_TOKEN"]+"/"+method
    result=request(url,data=urllib.parse.urlencode(data).encode() if data is not None else None)
    if not result.get("ok"): raise RuntimeError("Telegram request failed")
    return result["result"]

def check():
    bars=candles()
    if not bars: raise RuntimeError("No completed candles")
    print("OANDA practice data verified:",len(bars),flush=True)
    telegram("getMe")
    print("Telegram bot authentication verified",flush=True)

if __name__=="__main__":
    try:
        check()
    except Exception as e:
        print("Connection check failed:",type(e).__name__,flush=True)
        raise SystemExit(1) from None
