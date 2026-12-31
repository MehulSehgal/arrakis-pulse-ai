from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles

from ml import models

app = FastAPI(title="Arrakis Pulse AI")


@app.get("/api/dashboard")
def dashboard(
    delay: int = Query(0, ge=0, le=15),
    use: int = Query(0, ge=-50, le=50),
    wind: float = Query(35, ge=0, le=120),
    pressure: float = Query(4, ge=0, le=20),
    humidity: float = Query(18, ge=2, le=40),
):
    risk = models.storm_risk(wind, pressure, humidity)
    heat = 3 * risk
    resources, advice = {}, []
    for name in models.RESOURCES:
        now = models.simulate(name, delay, use, heat)
        now["baseline"] = models.simulate(name)["stock"]
        resources[name] = now
        if now["shortageDay"]:
            cut = models.ration_needed(name, delay, use, heat)
            fix = (
                f"Cut {name} use by {cut}% to last 30 days."
                if cut is not None
                else "Request an emergency convoy."
            )
            advice.append(
                {
                    "resource": name,
                    "text": f"{name.title()} runs out on day {now['shortageDay']}. {fix}",
                    "evidence": (
                        f"Forecast demand {now['avgDemand']} {now['unit']}/day, "
                        f"convoy delay {delay} days."
                    ),
                }
            )
    sites = []
    for name, yield_amount, exposure in [
        ("Shield Wall basin", 70, 0.3),
        ("Open erg", 120, 0.9),
        ("Rock shelf", 90, 0.55),
    ]:
        sites.append(
            {
                "name": name,
                "yield": yield_amount,
                "safeYield": round(yield_amount * (1 - risk * exposure)),
                "exposure": exposure,
            }
        )
    return {
        "risk": round(risk * 100),
        "resources": resources,
        "advice": advice,
        "anomalies": models.anomalies(),
        "sites": sites,
    }


app.mount(
    "/",
    StaticFiles(directory=Path(__file__).resolve().parent / "dist", html=True),
    name="frontend",
)
