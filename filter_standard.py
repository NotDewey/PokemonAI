import json

# Load raw data
with open("tcg_raw.json", "r") as f:
    raw_cards = json.load(f)

standard_cards = []

for card in raw_cards:
    legalities = card.get("legalities", {})
    if legalities.get("standard") == "Legal":
        standard_cards.append(card)

# Save filtered dataset
with open("tcg_standard_raw.json", "w") as f:
    json.dump(standard_cards, f, indent=2)

print("Standard legal Pokémon cards saved:", len(standard_cards))
