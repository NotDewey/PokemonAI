import json

INPUT_FILE = "tcg_temporal_competitive.json"
OUTPUT_FILE = "tcg_temporal_competitive_tagged.json"

# --- ADD THIS FUNCTION HERE ---
def safe_int(value, default=0):
    """Clean strings like '120' or '120 HP' into integers."""
    if value is None:
        return default
    try:
        if isinstance(value, int):
            return value
        s = str(value)
        cleaned = "".join(ch for ch in s if ch.isdigit())
        return int(cleaned) if cleaned else default
    except Exception:
        return default
# ------------------------------

def detect_role(card):
    hp = safe_int(card.get("hp"))
    # ... rest of your logic ...

def detect_role(card):
    hp = safe_int(card.get("hp"))
    dmg = safe_int(card.get("max_damage"))
    energy = safe_int(card.get("min_energy_cost"))
    stage = card.get("stage", [])
    name = card.get("name", "").lower()
    tags = [t.lower() for t in card.get("tags", [])]

    # 1. Setup Attacker (The Stage 2 Bosses)
    if "stage 2" in [s.lower() for s in stage]:
        if dmg >= 120 or "ex" in tags:
            return "Setup Attacker"

    # 2. Primary Attacker (Big Basic ex/V or High Damage non-ex)
    # This catches Raging Bolt ex AND Roaring Moon (Ancient)
    if (hp >= 210 and "ex" in tags) or (dmg >= 140):
        return "Primary Attacker"

    # 3. Tempo Attacker (The Speedsters)
    if energy <= 2 and dmg >= 90:
        return "Tempo Attacker"

    # 4. Tank (Survivability)
    if hp >= 230 or (hp >= 180 and "ancient" in tags): # Ancient cards often have HP boosts
        return "Tank"

    # 5. Default
    return "Support / Utility"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    cards = json.load(f)

for c in cards:
    if c["supertype"] == "Pokémon":
        c["role"] = detect_role(c)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(cards, f, indent=2)

print("Tagged roles and saved new file.")
