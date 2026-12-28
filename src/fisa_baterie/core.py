import json
from pathlib import Path


def load_config(explicit=None):
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd() / "config" / "default.json")
    candidates.append(Path(__file__).resolve().parents[2] / "config" / "default.json")
    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("Lipsește config/default.json")

def run(data, config):
    kwh = float(data.get("kwh") or 0)
    project = float(data.get("project") or 0)
    blocks = []
    if not data.get("prosumer"):
        blocks.append("Trebuie să fie deja prosumator, pe numele lui, cu contract și certificat de racordare.")
    if kwh < config["min_kwh"]:
        blocks.append(f"Sub {config['min_kwh']} kWh nu intră.")
    if data.get("chemistry") == "lead":
        blocks.append("Plumbul nu e eligibil. Li-ion, LiFePO4 sau Na-ion.")
    if data.get("chemistry") == "unknown":
        blocks.append("Chimie neconfirmată. Nu promite punctajul până nu vezi fișa.")
    if not data.get("new_battery"):
        blocks.append("Bateria trebuie să fie nouă.")
    if project <= 0:
        blocks.append("Lipsește valoarea proiectului.")
    subsidy = min(config["max_subsidy"], config["grant_share"] * max(project, 0), config["lei_per_kwh"] * max(kwh, 0))
    own = max(0.0, project - subsidy)
    raw = 37.5 * (own / subsidy if subsidy else 0) - 2.5
    points_own = min(35, max(10, raw))
    points_kwh = min(40, max(0, 4 * kwh - 20))
    points_prev = 0 if data.get("previous_funding") else 25
    return {
        "eligible": not blocks,
        "blocks": blocks,
        "subsidy": round(subsidy, 2),
        "own": round(own, 2),
        "points_own": points_own,
        "points_kwh": points_kwh,
        "points_prev": points_prev,
        "points": points_own + points_kwh + points_prev,
        "own_warn": raw < 10,
    }
