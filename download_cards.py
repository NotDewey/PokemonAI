import requests
import json
import time

API_KEY = "2efa3288-a183-4d0a-b06c-94561fd4c4fd"

headers = {
    "X-Api-Key": API_KEY
}

BASE = "https://api.pokemontcg.io/v2"

all_pokemon = []

# Step 1: Get all sets
sets_response = requests.get(f"{BASE}/sets", headers=headers)

print("SETS STATUS:", sets_response.status_code)
print("SETS RESPONSE:", sets_response.text[:300])

if sets_response.status_code != 200:
    print("Failed to fetch sets")
    exit()

sets_data = sets_response.json()["data"]

print("Total sets found:", len(sets_data))

# Step 2: Download Pokémon from each set
for s in sets_data:
    set_id = s["id"]
    print("Fetching set:", set_id)

    page = 1
    while True:
        params = {
            "q": f'set.id:{set_id} supertype:"Pokémon"',
            "page": page,
            "pageSize": 100
        }

        response = requests.get(f"{BASE}/cards", headers=headers, params=params)

        if response.status_code != 200:
            print("Error on set", set_id)
            break

        cards = response.json()["data"]

        if not cards:
            break

        all_pokemon.extend(cards)
        print(f"  Page {page}, total saved: {len(all_pokemon)}")

        page += 1
        time.sleep(0.2)

# Step 3: Save file
with open("tcg_raw.json", "w") as f:
    json.dump(all_pokemon, f, indent=2)

print("Done. Total Pokémon cards saved:", len(all_pokemon))
