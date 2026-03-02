import requests

API_KEY = "2efa3288-a183-4d0a-b06c-94561fd4c4fd"

headers = {
    "X-Api-Key": API_KEY
}

response = requests.get(
    "https://api.pokemontcg.io/v2/sets",
    headers=headers,
    timeout=30
)

sets = response.json()["data"]

for s in sets:
    if "Temporal" in s["name"]:
        print(s["name"], "->", s["id"])
