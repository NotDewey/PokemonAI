import json
import os

IN_FILE_CANDIDATES = [
    "tcg_standard_raw.json",
    "tcg_standard.json",
    "tcg_standard_pokemon.json",
]

OUT_FILE = "tcg_smart.json"


def pick_infile():
    for p in IN_FILE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Couldn't find any of: {IN_FILE_CANDIDATES}")


def safe_int(x, default=None):
    try:
        if x is None:
            return default
        return int(x)
    except Exception:
        return default


def infer_tags(entry):
    tags = set(entry.get("tags", []) or [])

    hp = safe_int(entry.get("hp"), default=0) or 0
    max_damage = safe_int(entry.get("max_damage"), default=0) or 0
    min_energy_cost = safe_int(entry.get("min_energy_cost"), default=99)
    retreat = safe_int(entry.get("retreatCost"), default=None)

    stage = entry.get("stage", []) or []
    if isinstance(stage, str):
        stage = [stage]

    # Examples (tweak as you like)
    if max_damage >= 150 and (min_energy_cost is not None and min_energy_cost <= 2):
        tags.add("main_attacker")
        tags.add("fast_attacker")

    if hp >= 160 and (min_energy_cost is not None and min_energy_cost >= 3):
        tags.add("tank")

    # Retreat can be None; only tag if we actually have a number
    if retreat is not None and retreat <= 1:
        tags.add("pivot")

    # crude engine heuristic
    if max_damage <= 60 and (min_energy_cost is not None and min_energy_cost <= 2):
        tags.add("draw_engine")

    entry["tags"] = sorted(tags)
    return entry["tags"]


def main():
    in_file = pick_infile()
    with open(in_file, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # raw can be list or dict depending on your earlier scripts
    if isinstance(raw, dict) and "data" in raw:
        raw = raw["data"]

    smart = []
    for c in raw:
        entry = dict(c)

        # normalize a few fields your deck builder expects
        entry.setdefault("name", "")
        entry.setdefault("type", "")
        entry.setdefault("stage", entry.get("stage") or [])
        entry.setdefault("hp", entry.get("hp") or 0)
        entry.setdefault("max_damage", entry.get("max_damage") or 0)
        entry.setdefault("min_energy_cost", entry.get("min_energy_cost") or 99)
        entry.setdefault("weaknesses", entry.get("weaknesses") or [])
        entry.setdefault("evolvesFrom", entry.get("evolvesFrom", None))
        entry.setdefault("tags", entry.get("tags") or [])

        infer_tags(entry)
        smart.append(entry)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(smart, f, ensure_ascii=False, indent=2)

    print(f"Smart dataset created: {len(smart)} -> {OUT_FILE}")


if __name__ == "__main__":
    main()
