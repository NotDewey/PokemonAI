from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from build_deck import (
    build_full_deck,
    load_cards,
    find_card,
    find_final_evolution
)

app = FastAPI()

# =========================
# Load cards once at startup
# =========================
cards = load_cards()


# =========================
# Request Model
# =========================
class DeckRequest(BaseModel):
    pokemon_name: str
    opponent_type: str | None = None


# =========================
# Helper: Calculate Win Probability
# =========================
def calculate_matchup(card: dict, opponent_type: str | None):
    if not opponent_type:
        return None

    opp = opponent_type.strip().lower()

    weaknesses_raw = card.get("weaknesses", []) or []
    weakness_types = []

    for w in weaknesses_raw:
        if isinstance(w, str):
            weakness_types.append(w.strip().lower())
        elif isinstance(w, dict):
            t = w.get("type")
            if isinstance(t, str):
                weakness_types.append(t.strip().lower())

    if opp in weakness_types:
        return 35.0  # disadvantage
    return 65.0      # baseline advantage


# =========================
# Helper: Format Deck For Swift
# =========================
def format_section(section):
    return [f"{count}x {name}" for name, count in section]


# =========================
# Endpoint
# =========================
@app.post("/generate-deck")
def generate_deck(request: DeckRequest):

    # 🔹 Find base card
    base_card = find_card(cards, request.pokemon_name)

    if not base_card:
        raise HTTPException(status_code=404, detail="Card not found")

    # 🔹 Match CLI evolution targeting
    final_evo = find_final_evolution(cards, base_card)
    used_card = final_evo if final_evo else base_card

    # 🔹 Build deck using EXACT CLI logic
    deck, risk_text = build_full_deck(
        cards,
        request.pokemon_name,
        opponent_type=request.opponent_type
    )

    # 🔹 Clean JSON formatting
    formatted_deck = {
        "pokemon": format_section(deck.get("Pokemon", [])),
        "trainers": format_section(deck.get("Trainers", [])),
        "energy": format_section(deck.get("Energy", [])),
        "total": sum(
            count
            for section in ["Pokemon", "Trainers", "Energy"]
            for _, count in deck.get(section, [])
        )
    }

    # 🔹 Win probability using evolved card
    win_probability = calculate_matchup(used_card, request.opponent_type)

    return {
        "deck": formatted_deck,
        "risk_text": risk_text,
        "win_probability": win_probability
    }
