import json
import os

SMART_FILE_CANDIDATES = [
   "tcg_temporal_competitive_tagged.json",
]

SYNERGY_PARTNERS = {
    # Motor de Soporte Universal de la Expansión
    "stage 2": [
        ("Pidgeot ex", 2), ("Pidgey", 2), 
        ("Bibarel", 2), ("Bidoof", 2),
        ("Buddy-Buddy Poffin", 4), ("Rare Candy", 4) # Poffin es de Temporal Forces
    ],
    
    # Mecánicas de Pasado (Ancient) - Las Estrellas de TF
    "ancient": [
        ("Professor Sada's Vitality", 4), ("Ancient Booster Energy Capsule", 3),
        ("Roaming Moon", 2), ("Flutter Mane", 2), ("Koraidon", 2),
        ("Exploration's Guidance", 3), ("Awakening Drum", 1) # Awakening Drum es el ACE SPEC Ancient
    ],

    # Mecánicas de Futuro (Future) - Las Estrellas de TF
    "future": [
        ("Techno Radar", 4), ("Future Booster Energy Capsule", 3),
        ("Iron Crown ex", 4), ("Iron Hands ex", 1), ("Iron Hands", 1),
        ("Reboot Pod", 1) # Reboot Pod es el ACE SPEC Future
    ],

    # Soporte por Tipo Elemental (Cartas presentes en TF)
    "fire": [
        ("Incineroar ex", 1), ("Litten", 1), ("Torracat", 1),
        ("Magma Basin", 2)
    ],
    "metal": [
        ("Metang", 3), ("Beldum", 3), 
        ("Full Metal Lab", 2) # Estadio específico de TF
    ],
    "grass": [
        ("Torterra ex", 1), ("Grotle", 2), ("Turtwig", 2),
        ("Iron Leaves ex", 1)
    ],
    "water": [
        ("Walking Wake ex", 1), ("Feraligatr", 2), ("Croconaw", 1), ("Totodile", 2)
    ],
    "lightning": [
        ("Iron Hands ex", 1), ("Miraidon", 2), # El Miraidon de TF busca cartas Future
        ("Electric Generator", 4)
    ],
    "darkness": [
        ("Gengar ex", 1), ("Haunter", 1), ("Gastly", 1),
        ("Roaring Moon ex", 1)
    ],
    "fighting": [
        ("Koraidon ex", 1), ("Relicanth", 2) # Relicanth permite usar ataques de pre-evoluciones
    ]
}

def add_synergy_partners(deck, main_card, cards):
    # Usamos 'deck' como primer argumento para que coincida con el cuerpo de la función
    tags = [t.lower() for t in main_card.get("tags", [])]
    stage = get_stage(main_card, cards)
    main_type = main_card.get("types", [""])[0].lower()
    
    partners_to_add = []
    
    # Obtener datos del diccionario de sinergias
    if stage == 2:
        partners_to_add.extend(SYNERGY_PARTNERS.get("stage 2", []))
    
    if "ancient" in tags:
        partners_to_add.extend(SYNERGY_PARTNERS.get("ancient", []))
    elif "future" in tags:
        partners_to_add.extend(SYNERGY_PARTNERS.get("future", []))
        
    if main_type in SYNERGY_PARTNERS:
        partners_to_add.extend(SYNERGY_PARTNERS[main_type])

    for name, count in partners_to_add:
        if name == main_card["name"]:
            continue
            
        # Palabras clave para identificar Trainers de Temporal Forces
        trainers_keywords = [
            "patch", "basin", "generator", "irida", "mochi", 
            "energy", "capsule", "drum", "pod", "poffin", 
            "candy", "guidance", "vitality", "lab", "radar", "vessel"
        ]
        is_trainer = any(kw in name.lower() for kw in trainers_keywords)
        
        if is_trainer:
            # Aquí se soluciona el error: añadimos a la sección de Trainers del 'deck'
            add_card(deck["Trainers"], name, count)
        else:
            # Es un Pokémon de soporte (ej. Metang o Bibarel)
            partner_obj = next((c for c in cards if c["name"] == name), None)
            if partner_obj and partner_obj.get("evolvesFrom"):
                # Añade la línea de soporte (ej. Beldum -> Metang)
                add_card(deck["Pokemon"], partner_obj["evolvesFrom"], count)
                add_card(deck["Pokemon"], name, count)
            else:
                add_card(deck["Pokemon"], name, count)
                
# -------------------------
# Helpers
# -------------------------

def safe_int(value, default=0):
    try:
        if value is None:
            return default
        cleaned = "".join(ch for ch in str(value) if ch.isdigit())
        return int(cleaned) if cleaned else default
    except:
        return default

def add_card(section, name, count=1, cap=4):
    if not name or count <= 0:
        return

    for i, (n, c) in enumerate(section):
        if n == name:
            new_count = c + count
            if cap is not None:
                new_count = min(new_count, cap)
            section[i] = (n, new_count)
            return

    if cap is not None:
        count = min(count, cap)

    section.append((name, count))

def total_count(section):
    return sum(c for _, c in section)

def deck_total(deck):
    return (
        total_count(deck["Pokemon"]) +
        total_count(deck["Trainers"]) +
        total_count(deck["Energy"])
    )

def finalize_to_60(deck):
    # 1. FORZAR el mínimo de 10 energías
    current_energy_total = sum(count for _, count in deck["Energy"])
    if current_energy_total < 10:
        e_name = deck["Energy"][0][0] if deck["Energy"] else "Darkness Energy"
        needed = 10 - current_energy_total
        if deck["Energy"]:
            deck["Energy"][0] = (e_name, deck["Energy"][0][1] + needed)
        else:
            deck["Energy"].append((e_name, needed))

    # 2. SI FALTA: Rellenar con Trainers útiles hasta llegar a 60
    filler_trainers = ["Iono", "Nest Ball", "Ultra Ball", "Arven"]
    while deck_total(deck) < 60:
        added = False
        for t_name in filler_trainers:
            if deck_total(deck) >= 60: break
            if add_card(deck["Trainers"], t_name, 1, cap=4):
                added = True
        if not added: # Si ya todo está al máximo, más energía
            e_name, e_count = deck["Energy"][0]
            deck["Energy"][0] = (e_name, e_count + 1)

    # 3. SI SOBRA: Recortar cartas sobrantes hasta llegar a 60
    # Prioridad de recorte: Cartas técnicas -> Energía (si hay > 10) -> Supporters
    while deck_total(deck) > 60:
        # Intentamos quitar de las "techs" de 1 copia que pusimos al final
        techs_to_cut = ["Professor's Research", "Artazon", "Technical Machine: Evolution", "Lost Vacuum"]
        removed = False
        for t_name in techs_to_cut:
            for i, (name, count) in enumerate(deck["Trainers"]):
                if name == t_name and count > 0:
                    if count == 1: deck["Trainers"].pop(i)
                    else: deck["Trainers"][i] = (name, count - 1)
                    removed = True
                    break
            if removed or deck_total(deck) == 60: break
        
        # Si aún sobra, quitamos energía (pero solo si tenemos más de 10)
        if not removed and deck_total(deck) > 60:
            e_name, e_count = deck["Energy"][0]
            if e_count > 10:
                deck["Energy"][0] = (e_name, e_count - 1)
            else:
                # Si llegamos aquí y hay 10 energías, quitamos el último trainer de la lista
                deck["Trainers"][-1] = (deck["Trainers"][-1][0], deck["Trainers"][-1][1] - 1)
    return deck
            
def pick_energy_name(card):
    types = card.get("types", [])
    if not types:
        return "Basic Energy"
    return f"{types[0]} Energy"

def init_deck(main_card):
    """Inicializa la estructura del diccionario del mazo."""
    return {
        "Role": detect_role(main_card),
        "Archetype": "Standard",
        "Pokemon": [],
        "Trainers": [],
        "Energy": [],
        "Reasoning": [f"Mazo construido alrededor de {main_card['name']}."]
    }

# -------------------------
# Data Loading
# -------------------------

def load_cards():
    path = None
    for p in SMART_FILE_CANDIDATES:
        if os.path.exists(p):
            path = p
            break
    if not path:
        raise FileNotFoundError("No smart card file found.")

    with open(path, "r", encoding="utf-8") as f:
        cards = json.load(f)

    for c in cards:
        c.setdefault("name", "")
        c.setdefault("tags", [])
        c.setdefault("types", [])
        c.setdefault("stage", [])
        c.setdefault("hp", 0)
        c.setdefault("max_damage", 0)
        c.setdefault("min_energy_cost", 99)
        c.setdefault("weaknesses", [])
        c.setdefault("evolvesFrom", None)

        if isinstance(c["stage"], str):
            c["stage"] = [c["stage"]]
        if isinstance(c["tags"], str):
            c["tags"] = [c["tags"]]
        if isinstance(c["types"], str):
            c["types"] = [c["types"]]

    return cards

def find_card(cards, name):
    name = name.lower().strip()
    for c in cards:
        if c["name"].lower().strip() == name:
            return c
    return None

# -------------------------
# Evolution Handling
# -------------------------

def get_stage(card, cards):
    if not card.get("evolvesFrom"):
        return 0

    parent = next((c for c in cards if c["name"] == card["evolvesFrom"]), None)
    if parent and parent.get("evolvesFrom"):
        return 2
    return 1

def find_final_evolution(cards, card):
    current = card
    while True:
        next_stage = next((c for c in cards if c.get("evolvesFrom") == current["name"]), None)
        if not next_stage:
            break
        current = next_stage
    return current

# -------------------------
# Classification
# -------------------------

def detect_role(card):
    tags = [t.lower() for t in card.get("tags", [])]
    hp = safe_int(card.get("hp"))
    dmg = safe_int(card.get("max_damage"))
    energy = safe_int(card.get("min_energy_cost"))

    if "ex" in tags:
        return "Primary Attacker"
    if dmg >= 150:
        return "Primary Attacker"
    if hp >= 180:
        return "Tank"
    if energy <= 2 and dmg >= 100:
        return "Tempo"
    return "Support"

def classify_card(cards, card):
    role = detect_role(card)
    stage = get_stage(card, cards)
    tags = [t.lower() for t in card.get("tags", [])]

    if "ex" in tags:
        return "CORE"

    if stage == 2:
        return "CORE"

    if stage == 1:
        return "EVOLUTION"

    if role == "Support":
        return "SUPPORT"

    return "SUPPORT"

# -------------------------
# Deck Builders
# -------------------------

def build_core_deck(cards, main_card):
    deck = init_deck(main_card)
    role = detect_role(main_card)
    stage = get_stage(main_card, cards)
    tags = [t.lower() for t in main_card.get("tags", [])]
    
    deck = {
        "Role": detect_role(main_card),
        "Archetype": "Core Build",
        "Pokemon": [],
        "Trainers": [],
        "Energy": [],
        "Reasoning": [f"Built around {main_card['name']} as primary focus."]
    }

    # Evolution line
    if stage == 0:
        add_card(deck["Pokemon"], main_card["name"], 4)

    elif stage == 1:
        base = main_card.get("evolvesFrom")
        if base: add_card(deck["Pokemon"], base, 4)
        add_card(deck["Pokemon"], main_card["name"], 3)

    else:
        stage1_name = main_card.get("evolvesFrom")
        stage1_obj = next((c for c in cards if c["name"] == stage1_name), None)
        base_name = stage1_obj.get("evolvesFrom") if stage1_obj else None
        if base_name: add_card(deck["Pokemon"], base_name, 4)
        if stage1_name: add_card(deck["Pokemon"], stage1_name, 2) # Línea 4-2-3 es común con Rare Candy
        add_card(deck["Pokemon"], main_card["name"], 3)

    # --- 1.5 AÑADIR COMPAÑEROS DE SINERGIA ---
    add_synergy_partners(deck, main_card, cards)

    # --- 2. Trainer Core Inteligente ---
    # Lista básica para todos
    trainers = [
        ("Nest Ball", 4), ("Ultra Ball", 4), ("Professor's Research", 4),
        ("Iono", 3), ("Boss's Orders", 2), ("Super Rod", 2)
    ]
    for n, c in trainers:
        add_card(deck["Trainers"], n, c)

    # --- 3. Lógica de Mecánicas Especiales (Ancient / Future) ---
    
    # CASO ANCIENT: Necesita a la Profesora Albora (Sada) para cargar energía
    if "ancient" in tags:
        deck["Archetype"] = "Ancient Box / Turbo"
        trainers.append(("Professor Sada's Vitality", 4))
        trainers.append(("Ancient Booster Energy Capsule", 3))
        trainers.append(("Explorer's Guidance", 3))
        # ACE SPEC sugerido para Ancient
        add_card(deck["Trainers"], "Awakening Drum", 1, cap=1)

    # CASO FUTURE: Necesita radares y generadores si es eléctrico
    elif "future" in tags:
        deck["Archetype"] = "Future Hands / Control"
        trainers.append(("Techno Radar", 4))
        trainers.append(("Future Booster Energy Capsule", 3))
        if "Lightning" in main_card.get("types", []):
            trainers.append(("Electric Generator", 4))
        # ACE SPEC sugerido para Future
        add_card(deck["Trainers"], "Reboot Pod", 1, cap=1)

    # AJUSTE PARA STAGE 2: Si la estrella es Fase 2, necesita estos motores
    if stage == 2:
        trainers.append(("Rare Candy", 4))
        trainers.append(("Arven", 4)) # Arven busca el Caramelo y un Item
        trainers.append(("Buddy-Buddy Poffin", 4)) # Para buscar los básicos de 70HP o menos
    else:
        trainers.append(("Arven", 2))
        trainers.append(("Switch", 2))

    for name, count in trainers:
        add_card(deck["Trainers"], name, count)

    # --- 3. ACE SPEC (El toque de 2026) ---
    # Añadimos una carta rosa obligatoria
    ace_spec = "Prime Catcher" # Universalmente buena
    if stage == 2: ace_spec = "Hero's Cape" # Para que tu Fase 2 tenga muchísima vida
    add_card(deck["Trainers"], ace_spec, 1, cap=1)

    # --- 4. Energía y Cierre ---
    energy_name = pick_energy_name(main_card)
    add_card(deck["Energy"], energy_name, 10)

    finalize_to_60(deck)
    return deck

def build_support_shell(cards, scanned_card):
    deck = {
        "Role": "Tech / Support",
        "Archetype": "Meta Shell",
        "Pokemon": [],
        "Trainers": [],
        "Energy": [],
        "Reasoning": [f"{scanned_card['name']} added as 1-of tech."]
    }

    add_card(deck["Pokemon"], scanned_card["name"], 1)

    trainers = [
        ("Nest Ball", 4),
        ("Ultra Ball", 4),
        ("Professor's Research", 4),
        ("Iono", 3),
        ("Boss's Orders", 2),
        ("Switch", 2),
        ("Super Rod", 2),
        ("Arven", 2)
    ]

    for name, count in trainers:
        add_card(deck["Trainers"], name, count)

    add_card(deck["Energy"], "Basic Energy", 12)

    finalize_to_60(deck)
    return deck

# -------------------------
# Weakness Check
# -------------------------

def weakness_text(card, opponent_type):
    if not opponent_type:
        return None

    weaknesses = card.get("weaknesses", [])
    for w in weaknesses:
        if isinstance(w, dict):
            if w.get("type", "").lower() == opponent_type.lower():
                return f"⚠️ Weak to {opponent_type}"
        elif isinstance(w, str):
            if w.lower() == opponent_type.lower():
                return f"⚠️ Weak to {opponent_type}"

    return f"✅ No direct weakness vs {opponent_type}"

# -------------------------
# CLI
# -------------------------

def print_deck(deck, risk=None):
    print("\n=== Strategic Analysis ===")
    print("Role:", deck["Role"])
    print("Archetype:", deck["Archetype"])
    for r in deck["Reasoning"]:
        print("-", r)

    if risk:
        print(risk)

    print("\n=== Decklist ===\n")

    print("Pokemon:")
    for n, c in deck["Pokemon"]:
        print(f"{c}x {n}")

    print("\nTrainers:")
    for n, c in deck["Trainers"]:
        print(f"{c}x {n}")

    print("\nEnergy:")
    for n, c in deck["Energy"]:
        print(f"{c}x {n}")

    print("\nTotal:", deck_total(deck))

def export_ptcgl(deck, path="deck_export_ptcgl.txt"):
    lines = []
    lines.append("Pokémon:")
    for n, c in deck["Pokemon"]:
        lines.append(f"{c} {n}")
    lines.append("")
    lines.append("Trainer:")
    for n, c in deck["Trainers"]:
        lines.append(f"{c} {n}")
    lines.append("")
    lines.append("Energy:")
    for n, c in deck["Energy"]:
        lines.append(f"{c} {n}")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path

def build_stage2_setup_deck(cards, main_card):
    deck = init_deck(main_card)
    deck["Archetype"] = "Stage 2 Competitive"

    # 1. Pokémon: Línea principal y Soportes (Bibarel/Pidgeot/Metang)
    build_main_line(cards, deck["Pokemon"], main_card)
    add_synergy_partners(deck, main_card, cards)
    
    # 2. Trainers ESENCIALES (Los que no pueden faltar)
    # Reducimos un poco los de "relleno" para dar aire a la energía
    essential_trainers = [
        ("Rare Candy", 4), ("Arven", 4), ("Buddy-Buddy Poffin", 4),
        ("Ultra Ball", 4), ("Nest Ball", 3), ("Iono", 3),
        ("Boss's Orders", 2), ("Super Rod", 2), ("Hero's Cape", 1)
    ]
    for n, c in essential_trainers:
        add_card(deck["Trainers"], n, c)

    # 3. ENERGÍA: Establecemos un mínimo competitivo de 10
    energy_name = pick_energy_name(main_card)
    add_card(deck["Energy"], energy_name, 10)

    # 4. RELLENO TÉCNICO: Solo si sobra espacio después de asegurar lo anterior
    tech_cards = [
        ("Counter Catcher", 1), ("Lost Vacuum", 1), 
        ("Artazon", 1), ("Technical Machine: Evolution", 1),
        ("Professor's Research", 1)
    ]
    
    # Añadimos techs solo si no nos pasamos de 60
    for n, c in tech_cards:
        if deck_total(deck) + c <= 60:
            add_card(deck["Trainers"], n, c)

    # 5. Finalizar: Si aún falta algo (raro), se pone un poco más de energía
    finalize_to_60(deck)
    return deck

def build_ancient_big_basic_deck(cards, main_card):
    deck = init_deck(main_card)
    deck["Archetype"] = "Ancient Box"

    add_card(deck["Pokemon"], main_card["name"], 3)
    
    # CORRECCIÓN: Pasar deck completo
    add_synergy_partners(deck, main_card, cards) 
    
    ancient_trainers = [
        ("Professor Sada's Vitality", 4), ("Ancient Booster Energy Capsule", 3),
        ("Nest Ball", 4), ("Iono", 3), ("Earthen Vessel", 4)
    ]
    for n, c in ancient_trainers:
        add_card(deck["Trainers"], n, c)

    add_card(deck["Energy"], pick_energy_name(main_card), 10)
    finalize_to_60(deck)
    return deck

def build_future_big_basic_deck(cards, main_card):
    deck = init_deck(main_card)
    deck["Archetype"] = "Future Box"

    # 1. Pokémon: Añadimos 3 copias del protagonista (ej. Iron Leaves ex)
    add_card(deck["Pokemon"], main_card["name"], 3)
    
    # --- LA CORRECCIÓN CLAVE ---
    # Cambia deck["Pokemon"] por solo deck
    add_synergy_partners(deck, main_card, cards) 
    
    # 2. Trainers específicos de Futuro
    future_trainers = [
        ("Techno Radar", 4), ("Future Booster Energy Capsule", 3),
        ("Arven", 4), ("Professor's Research", 3), ("Iono", 2)
    ]
    for n, c in future_trainers:
        add_card(deck["Trainers"], n, c)

    # 3. Energía y Relleno
    add_card(deck["Energy"], pick_energy_name(main_card), 10)
    finalize_to_60(deck)
    return deck

def build_main_line(cards, pokemon_list, main_card):
    """
    Construye la línea evolutiva completa 4-2-3 (ideal para usar con Rare Candy).
    """
    # 1. Añadir el Pokémon Estrella (3 copias del Stage 2 o ex)
    add_card(pokemon_list, main_card["name"], 3)
    
    # 2. Buscar al "Padre" (Etapa 1: Metang / Haunter / Primeape)
    if main_card.get("evolvesFrom"):
        stage1_name = main_card["evolvesFrom"]
        add_card(pokemon_list, stage1_name, 2)
        
        # 3. Buscar al "Abuelo" (Etapa Básica: Beldum / Gastly / Mankey)
        stage1_obj = next((c for c in cards if c["name"] == stage1_name), None)
        if stage1_obj and stage1_obj.get("evolvesFrom"):
            base_name = stage1_obj["evolvesFrom"]
            add_card(pokemon_list, base_name, 4)
        else:
            # Si el Stage 1 es en realidad el básico
            add_card(pokemon_list, stage1_name, 4)

def build_full_deck(cards, pokemon_name, opponent_type=None):
    
    card = find_card(cards, pokemon_name)

    if not card:
        raise ValueError("Card not found.")

    # 🔥 EXACT same evolution targeting logic
    final_evo = find_final_evolution(cards, card)
    if final_evo:
        card = final_evo

    tags = [t.lower() for t in card.get("tags", [])]

    # 🔥 EXACT same build logic as CLI
    if "ancient" in tags:
        deck = build_ancient_big_basic_deck(cards, card)
    elif "future" in tags:
        deck = build_future_big_basic_deck(cards, card)
    elif "Stage 2" in card.get("stage", []):
        deck = build_stage2_setup_deck(cards, card)
    else:
        deck = build_core_deck(cards, card)

    risk = weakness_text(card, opponent_type)

    return deck, risk

def calculate_matchup(card: dict, opponent_type: str | None):
    if not opponent_type:
        return None

    opp = opponent_type.strip().lower()

    weaknesses_raw = card.get("weaknesses", []) or []

    # weaknesses can be:
    # - list[str]
    # - list[{"type": "...", "value": "..."}]
    # - weird/empty
    weakness_types: list[str] = []

    for w in weaknesses_raw:
        if isinstance(w, str):
            weakness_types.append(w.strip().lower())
        elif isinstance(w, dict):
            t = w.get("type")
            if isinstance(t, str):
                weakness_types.append(t.strip().lower())

    # Simple baseline probability
    if opp in weakness_types:
        return 35.0  # disadvantage
    return 65.0      # baseline

def main():
    cards = load_cards()

    name = input("Enter Pokémon name: ").strip()
    card = find_card(cards, name)

    if not card:
        print("Card not found.")
        return
    
    final_evo = find_final_evolution(cards, card)
    if final_evo:
        print(f"Targeting evolution: {final_evo['name']}")
        card = final_evo 
    
    opponent = input("Optional: Opponent type: ").strip()
    opponent = opponent if opponent else None
    
    tags = [t.lower() for t in card.get("tags", [])]
    stage = get_stage(card, cards)

    if "ancient" in tags:
        deck = build_ancient_big_basic_deck(cards, card)
    elif "future" in tags:
        deck = build_future_big_basic_deck(cards, card)
    elif "Stage 2" in card.get("stage", []):
        deck = build_stage2_setup_deck(cards, card)
    else:
        deck = build_core_deck(cards, card)

    risk = weakness_text(card, opponent)
    print_deck(deck, risk)

    out = export_ptcgl(deck)
    print(f"\nExported to {out}")

if __name__ == "__main__":
    main()
