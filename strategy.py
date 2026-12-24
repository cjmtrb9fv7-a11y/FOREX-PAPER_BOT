"""Pure strategy functions; no broker order interface."""
def ema(values, period):
    if len(values)<period: raise ValueError("Insufficient candles")
    result=sum(values[:period])/period
    for v in values[period:]: result+=(v-result)*2/(period+1)
    return result

def rsi(values, period=14):
    if len(values)<=period: raise ValueError("Insufficient candles")
    d=[b-a for a,b in zip(values,values[1:])]
    g=sum(max(x,0) for x in d[:period])/period
    l=sum(max(-x,0) for x in d[:period])/period
    for x in d[period:]:
        g=(g*(period-1)+max(x,0))/period
        l=(l*(period-1)+max(-x,0))/period
    return 50 if g==l==0 else 100 if l==0 else 100-100/(1+g/l)

def atr(candles, period=14):
    if len(candles)<=period: raise ValueError("Insufficient candles")
    tr=[max(b["high"]-b["low"],abs(b["high"]-a["close"]),abs(b["low"]-a["close"])) for a,b in zip(candles,candles[1:])]
    v=sum(tr[:period])/period
    for x in tr[period:]: v=(v*(period-1)+x)/period
    return v

def signal(frames):
    """Input chronological, completed candles only; returns candidate, not probability."""
    if any(len(frames[k])<60 for k in ("5m","15m","1h")): return None
    trends=[]
    for k in ("5m","15m","1h"):
        c=[x["close"] for x in frames[k]]
        trends.append(1 if ema(c,20)>ema(c,50) else -1)
    if len(set(trends))!=1: return None
    bars=frames["5m"]
    closes=[x["close"] for x in bars]
    direction=trends[0]
    momentum=rsi(closes)
    if direction==1 and 52<=momentum<=68 and closes[-1]>max(x["high"] for x in bars[-11:-1]): pass
    elif direction==-1 and 32<=momentum<=48 and closes[-1]<min(x["low"] for x in bars[-11:-1]): pass
    else: return None
    distance=max(1.5*atr(bars),0.0005)
    return {"direction":direction,"stop_distance":distance,"rsi":momentum}

def paper_plan(balance, entry, direction, distance, round_trip_cost=0.00015):
    if balance<=0 or entry<=0 or distance<=0 or direction not in (-1,1) or round_trip_cost<0: raise ValueError("Invalid plan")
    risk=balance*0.01
    units=int(risk/(distance+round_trip_cost))
    target_distance=2*(distance+round_trip_cost)+round_trip_cost
    return {"units":units,"entry":entry,"stop":entry-direction*distance,"target":entry+direction*target_distance,"risk_budget":risk}
