"""AI/ML layer. All data is simulated with a fixed seed."""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression, Ridge

rng = np.random.default_rng(42)

# name: (daily use, days of stock on hand, unit)
RESOURCES = {"water": (1200, 8, "L"), "fuel": (300, 9, "L"),
             "food": (180, 18, "kg"), "spice": (40, 14, "kg")}

# Demand forecasting: 120 days of history, demand depends on temperature and trend
days = np.arange(120)
temp = 40 + 5 * np.sin(days / 9) + rng.normal(0, 1, 120)
forecasters = {}
for name, (base, _, _) in RESOURCES.items():
    use = base * (1 + 0.012 * (temp - 40) + 0.0003 * (days - 120)) + rng.normal(0, base * 0.03, 120)
    forecasters[name] = Ridge().fit(np.c_[days, temp], use)

# Sandstorm risk: features are wind (km/h), pressure drop (hPa), humidity (%)
X = rng.uniform([0, 0, 2], [120, 20, 40], (600, 3))
score = 0.07 * X[:, 0] + 0.3 * X[:, 1] - 0.08 * X[:, 2] - 5
storm_model = LogisticRegression(max_iter=2000).fit(X, rng.random(600) < 1 / (1 + np.exp(-score)))

def storm_risk(wind, pressure_drop, humidity):
    return float(storm_model.predict_proba([[wind, pressure_drop, humidity]])[0, 1])

def simulate(name, delay=0, use_change=0, temp_rise=0, horizon=30):
    base, cover, unit = RESOURCES[name]
    future = np.arange(120, 120 + horizon)
    t = 40 + 5 * np.sin(future / 9) + temp_rise
    demand = forecasters[name].predict(np.c_[future, t]) * (1 + use_change / 100)
    stock, series, shortage = base * cover, [], None
    for i, d in enumerate(demand, 1):
        if i >= 6 + delay and (i - 6 - delay) % 10 == 0:  # convoy arrives
            stock += base * 10
        stock = max(0, stock - d)
        if stock == 0 and shortage is None:
            shortage = i
        series.append(round(float(stock)))
    return {"unit": unit, "stock": series, "shortageDay": shortage,
            "safety": base * 3, "avgDemand": round(float(demand.mean()))}

def ration_needed(name, delay, use_change, temp_rise):
    """Smallest cut in consumption (%) that avoids running out."""
    for cut in range(0, 71):
        if simulate(name, delay, use_change - cut, temp_rise)["shortageDay"] is None:
            return cut
    return None

def transactions():
    r = np.random.default_rng(7)
    items = list(RESOURCES)
    rows = []
    for i in range(80):
        item = items[i % 4]
        rows.append({"id": f"TX-{1000+i}", "item": item, "day": i // 4 + 1,
                     "quantity": round(float(RESOURCES[item][0] * r.normal(1, 0.08))),
                     "operator": f"OP-{r.integers(1, 6)}"})
    rows[53]["quantity"] *= 4
    rows[70]["quantity"] = round(rows[70]["quantity"] * 2.8)
    rows.append({**rows[62], "id": "TX-1080"})
    return rows

def anomalies():
    rows = transactions()
    ratio = np.array([[r["quantity"] / RESOURCES[r["item"]][0]] for r in rows])
    forest = IsolationForest(contamination=0.04, random_state=1).fit(ratio)
    seen, flagged = {}, []
    for r, pred, x in zip(rows, forest.predict(ratio), ratio[:, 0]):
        key = (r["item"], r["day"], r["quantity"], r["operator"])
        if key in seen:
            flagged.append({**r, "reason": f"Duplicate of {seen[key]}"})
        elif pred == -1 and abs(x - 1) > 0.4:
            flagged.append({**r, "reason": f"Withdrawal is {x:.1f}x the normal amount"})
        seen.setdefault(key, r["id"])
    return flagged
