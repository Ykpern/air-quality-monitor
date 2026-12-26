"""Cumulative exposure exceedances and consecutive-sample alerts."""

def analyze(data):
    limits={"pm":data["pm_threshold"],"co2":data["co2_threshold"]}
    report={}
    for signal,limit in limits.items():
        count=longest=consecutive=0; excess=0.0
        samples=[]
        for row in data["samples"]:
            value=row[signal]
            above=value>limit
            count+=above
            consecutive=consecutive+1 if above else 0
            longest=max(longest,consecutive)
            excess+=max(0,value-limit)
            samples.append({"value":value,"alert":consecutive>=data["window"]})
        report[signal]={"exceedances":count,"longest_run":longest,"excess_sample_sum":excess,"samples":samples}
    return {"channels":report}
