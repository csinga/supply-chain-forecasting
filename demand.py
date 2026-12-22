"""Demand forecasts and replenishment timing."""

from math import ceil, isfinite
from statistics import mean


def predict(history,horizon,period,method):
    if method=="average":
        return [mean(history[-2*period:])]*horizon
    if method=="seasonal":
        return [history[-period+i%period] for i in range(horizon)]
    level=history[0]
    for x in history[1:]:
        level=.35*x+.65*level
    return [level]*horizon


def analyze(data):
    lead,period=data["lead_days"],data["period"]
    if any(type(x)!=int or x<1 for x in (lead,period)) or not 0<data["quantile"]<=1:
        raise ValueError("Check lead time, season length and quantile")
    result={}
    for sku,series in data["daily"].items():
        if len(series)<2*period+4*lead or not all(isfinite(x) and x>=0 for x in series):
            raise ValueError("Insufficient or invalid daily demand")
        train=series[:-lead]
        errors={}
        for name in ("seasonal","average","smoothing"):
            errors[name]=[]
            for start in range(2*period,len(train)-lead+1,lead):
                predicted=sum(predict(train[:start],lead,period,name))
                errors[name].append(sum(train[start:start+lead])-predicted)
        score={k:mean(map(abs,values)) for k,values in errors.items()}
        best=min(score,key=score.get)
        misses=sorted(errors[best])
        buffer=max(0,misses[ceil(data["quantile"]*len(misses))-1])
        hold=sum(predict(train,lead,period,best))
        next_total=sum(predict(series,lead,period,best))
        result[sku]=dict(method=best,folds=len(misses),validation_mae=round(score[best],2),
                         test_forecast=round(hold,2),test_actual=sum(series[-lead:]),
                         next_lead_time=round(next_total,2),buffer=round(buffer,2),
                         reorder_point=ceil(next_total+buffer))
    return result

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path(__file__).with_name("example.json"))
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = analyze(payload)
        output = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
