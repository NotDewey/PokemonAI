import json

INPUT_FILE = "sv5.json"
OUTPUT_FILE = "tcg_temporal_competitive.json"

def safe_int(value):
    try:
        return int(str(value).replace("+", "").replace("×", "").strip())
    except:
        return 0

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    raw_cards = json.load(f)

clean_cards = []

for c in raw_cards:

    supertype = c.get("supertype")

    # Only keep Pokémon, Trainer, Energy
    if supertype not in ["Pokémon", "Trainer", "Energy"]:
        continue

    card = {
        "name": c.get("name"),
        "supertype": supertype,
        "types": c.get("types", []),
        "stage": c.get("subtypes", []),
        "hp": safe_int(c.get("hp")),
        "evolvesFrom": c.get("evolvesFrom"),
        "weaknesses": c.get("weaknesses", []),
        "attacks": [],
        "tags": []
    }

    # Process attacks
    attacks = c.get("attacks", [])
    max_damage = 0
    min_cost = 99

    for a in attacks:
        damage = safe_int(a.get("damage"))
        cost = len(a.get("cost", []))

        max_damage = max(max_damage, damage)
        min_cost = min(min_cost, cost)

    card["max_damage"] = max_damage
    card["min_energy_cost"] = min_cost if attacks else 99

    # Tag ex Pokémon
    if "ex" in card["name"].lower():
        card["tags"].append("ex")

    # Tag Ancient / Future
    subtypes = c.get("subtypes", [])
    if "Ancient" in subtypes:
        card["tags"].append("ancient")
    if "Future" in subtypes:
        card["tags"].append("future")

    clean_cards.append(card)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(clean_cards, f, indent=2)

print(f"Saved {len(clean_cards)} cleaned cards to {OUTPUT_FILE}")
