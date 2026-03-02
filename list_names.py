import json

with open("tcg_smart.json", "r") as f:
    cards = json.load(f)

names = sorted(set(card["name"] for card in cards))

for name in names:
    print(name)
