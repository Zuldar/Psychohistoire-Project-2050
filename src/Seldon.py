import json
import os
import random
from datetime import datetime

# --- 1. CONFIGURATION ---
HISTORY_FILE = 'data/history_full_v3.json' 
CURRENT_STATE_FILE = 'data/current_state.json'
RECENT_HISTORY_FILE = 'data/recent_history.json'
PROJECTION_FILE = 'data/projection_2036.json'
MEMORY_FILE = 'data/bot_memory.json'
WEIGHTS_FILE = 'data/weights.json'

SELDON_TERMS = {
    "energie": "l'Epuisement Energétique", 
    "environnement": "l'Entropie Climatique",
    "espace": "la Stagnation Exosphérique", 
    "demographie_social": "la Dissonance Sociale",
    "sante_bio": "la Dégradation Biologique", 
    "geopolitique": "la Friction Géopolitique",
    "technologie_ia": "la Variance Technologique", 
    "finance": "la Volatilité Economique",
    "information": "la Corruption de la Noosphère"
}

HISTORICAL_EVENTS = {
    "1914": "Rupture de l'équilibre des alliances",
    "1918": "Effondrement démographique viral",
    "1929": "Dislocation des vecteurs de crédit",
    "1939": "Friction cinétique globale",
    "1945": "Entropie géopolitique maximale",
    "1962": "Tension nucléaire critique",
    "1973": "Choc des ressources fossiles",
    "2001": "Asymétrie sécuritaire globale",
    "2008": "Toxicité des actifs financiers",
    "2020": "Pandémie systémique de classe 4",
    "2022": "Retour de la guerre haute intensité"
}

# --- 2. GESTION DES POIDS ---
def get_weights():
    if os.path.exists(WEIGHTS_FILE):
        with open(WEIGHTS_FILE, 'r') as f: 
            return json.load(f)
    default_weights = {
        "technologie_ia": 1.5, 
        "environnement": 1.2, 
        "energie": 1.0,
        "geopolitique": 1.3, 
        "demographie_social": 1.0, 
        "finance": 1.1,
        "sante_bio": 1.0, 
        "espace": 0.8, 
        "information": 0.9
    }
    save_json(WEIGHTS_FILE, default_weights)
    return default_weights

def recalibrate_weights(current_score, predicted_score, current_pillars):
    weights = get_weights()
    delta = current_score - predicted_score
    if abs(delta) < 5: 
        return weights, False
    
    if delta < 0:
        weakest = min(current_pillars, key=lambda k: current_pillars[k]['score'] if isinstance(current_pillars[k], dict) else current_pillars[k])
        weights[weakest] = round(min(1.5, weights[weakest] + 0.1), 2)
    else:
        strongest = max(current_pillars, key=lambda k: current_pillars[k]['score'] if isinstance(current_pillars[k], dict) else current_pillars[k])
        weights[strongest] = round(min(1.5, weights[strongest] + 0.1), 2)
    
    save_json(WEIGHTS_FILE, weights)
    return weights, True

# --- 3. UTILITAIRES ---
def load_json(filename):
    try:
        with open(filename, 'r') as f: 
            return json.load(f)
    except FileNotFoundError: 
        return None

def save_json(filename, data):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f: 
        json.dump(data, f, indent=4, ensure_ascii=False)

def calculate_stability(pillars, weights):
    """Calcul de l'ISM avec pondération"""
    total = 0
    weight_sum = 0
    for k, v in pillars.items():
        score = v['score'] if isinstance(v, dict) else v
        w = weights.get(k, 1.0)
        total += score * w
        weight_sum += w
    return round(total / weight_sum)

# --- 4. GÉNÉRATEUR D'HISTOIRE ---
def generate_full_history():
    print("📜 GÉNÉRATION INITIALE DES ARCHIVES...")
    history = []
    base_scores = { 
        1900:60, 1914:30, 1925:65, 1929:45, 1939:20, 1945:10, 
        1960:60, 1973:65, 1990:70, 2008:50, 2020:45, 2025:45 
    }
    current_val = base_scores[1900]
    
    for year in range(1900, 2026):
        if year in base_scores: 
            current_val = base_scores[year]
        else:
            next_y = min([k for k in base_scores if k > year], default=year)
            prev_y = max([k for k in base_scores if k < year], default=year)
            if next_y != prev_y:
                progress = (year - prev_y) / (next_y - prev_y)
                current_val = base_scores[prev_y] + (base_scores[next_y] - base_scores[prev_y]) * progress
            current_val += random.uniform(-2, 2)
        
        current_val = max(5, min(98, current_val))
        pillars = {}
        
        for k in SELDON_TERMS.keys():
            p_val = current_val + random.uniform(-10, 10)
            pillars[k] = max(5, min(100, p_val))

        if str(year) == "1929": pillars["finance"] = 15
        if str(year) == "1973": pillars["energie"] = 20
        if str(year) == "2008": pillars["finance"] = 35
        if str(year) == "2020": pillars["sante_bio"] = 30
        
        event_desc = HISTORICAL_EVENTS.get(str(year), "")
        history.append({ 
            "year": str(year), 
            "stability_index": round(current_val), 
            "pillars": pillars, 
            "description": event_desc 
        })
    
    save_json(HISTORY_FILE, history)
    return history

# --- 5. ARCHIVAGE ANNUEL ---
def archive_current_year(history, current_score, current_pillars):
    current_year_str = str(datetime.now().year)
    found = False
    for entry in history:
        if entry['year'] == current_year_str:
            entry['stability_index'] = current_score
            simple_pillars = {}
            for k, v in current_pillars.items():
                simple_pillars[k] = v['score'] if isinstance(v, dict) else v
            entry['pillars'] = simple_pillars
            found = True
            break
    
    if not found:
        simple_pillars = {}
        for k, v in current_pillars.items():
            simple_pillars[k] = v['score'] if isinstance(v, dict) else v
        history.append({
            "year": current_year_str,
            "stability_index": current_score,
            "pillars": simple_pillars,
            "description": ""
        })
    
    save_json(HISTORY_FILE, history)
    print(f"💾 Archivage annuel : {current_year_str} sauvegardé (Score: {current_score}%).")
    return history

# --- 6. ARCHIVAGE MENSUEL ---
def archive_monthly_snapshot(current_state):
    year_month = datetime.now().strftime("%Y-%m")
    monthly_dir = "data/monthly"
    os.makedirs(monthly_dir, exist_ok=True)
    monthly_file = f"{monthly_dir}/{year_month}.json"
    save_json(monthly_file, current_state)
    print(f"📅 Archive mensuelle créée : {monthly_file}")
    return monthly_file

# --- 7. EXÉCUTION PRINCIPALE ---
def update_seldon():
    print("🔮 Démarrage Seldon Bot V37...")
    weights = get_weights()

    # A. CHARGEMENT
    history = load_json(HISTORY_FILE)
    if not history: 
        history = generate_full_history()
    
    current = load_json(CURRENT_STATE_FILE)
    if not current: 
        print("❌ ERREUR : current_state.json introuvable !")
        return

    # B. CALCUL DU SCORE
    new_score = calculate_stability(current['pillars'], weights)
    current['stability_index'] = new_score
    current['date'] = datetime.now().strftime("%Y-%m-%d %H:%M")

    # B2. CALCUL DES TENDANCES PAR PILIER (vs mois précédent)
    monthly_dir_check = "data/monthly"
    previous_pillars = None
    if os.path.exists(monthly_dir_check):
        prev_files = sorted([f for f in os.listdir(monthly_dir_check) if f.endswith('.json') and f < datetime.now().strftime('%Y-%m') + '.json'])
        if prev_files:
            last_month = load_json(f"{monthly_dir_check}/{prev_files[-1]}")
            if last_month:
                previous_pillars = last_month.get('pillars', {})

    for k, v in current['pillars'].items():
        score = v['score'] if isinstance(v, dict) else v
        trend = "stable"
        if previous_pillars and k in previous_pillars:
            prev_entry = previous_pillars[k]
            prev_score = prev_entry['score'] if isinstance(prev_entry, dict) else prev_entry
            diff = score - prev_score
            if diff > 1:
                trend = "up"
            elif diff < -1:
                trend = "down"
        if isinstance(v, dict):
            v['trend'] = trend
        else:
            current['pillars'][k] = {"score": score, "trend": trend}

    # C. AUTO-CORRECTION
    memory = load_json(MEMORY_FILE) or { 
        "last_run_date": None, 
        "predicted_score_for_today": None, 
        "accuracy_history": [] 
    }
    
    divergence_msg = None
    was_recalibrated = False

    if memory.get("predicted_score_for_today"):
        predicted = memory["predicted_score_for_today"]
        delta = abs(new_score - predicted)
        accuracy = max(0, 100 - (delta * 3))
        memory["accuracy_history"].append(accuracy)
        if len(memory["accuracy_history"]) > 10: 
            memory["accuracy_history"].pop(0)
        avg_acc = int(sum(memory["accuracy_history"]) / len(memory["accuracy_history"]))
        weights, was_recalibrated = recalibrate_weights(new_score, predicted, current['pillars'])
        if delta > 8: 
            divergence_msg = f"⚠️ DIVERGENCE SELDON (Delta: {delta})"
        if was_recalibrated: 
            divergence_msg = "🔧 PROTOCOLE DE RECALIBRATION ACTIVÉ"
        current['model_accuracy'] = avg_acc
    else: 
        current['model_accuracy'] = 100
    
    memory["predicted_score_for_today"] = new_score  # V2: plus de prédiction aléatoire
    save_json(MEMORY_FILE, memory)

    # D. DATE DE CRISE
    current_year = datetime.now().year
    years_until_crisis = max(1, min(9, int((new_score - 25) / 5)))
    crisis_year = current_year + years_until_crisis

    # E. ARCHIVES
    history = archive_current_year(history, new_score, current['pillars'])

    past_crises = []
    for e in history:
        if e.get('description'):
            past_crises.append({
                "year": str(e['year']), 
                "score": e['stability_index'], 
                "desc": e['description']
            })
    current['archives'] = past_crises

    # Mise à jour recent_history depuis archives mensuelles
    monthly_dir = "data/monthly"
    recent = []
    if os.path.exists(monthly_dir):
        files = sorted([f for f in os.listdir(monthly_dir) if f.endswith('.json')])[-12:]
        for f in files:
            snap = load_json(f"{monthly_dir}/{f}")
            if snap:
                recent.append({
                    "year": snap.get("date", f.replace(".json", "")),
                    "stability_index": snap.get("stability_index", 0),
                    "pillars": {k: (v['score'] if isinstance(v, dict) else v)
                                for k, v in snap.get("pillars", {}).items()}
                })
    
    if recent:
        save_json(RECENT_HISTORY_FILE, recent)
    else:
        save_json(RECENT_HISTORY_FILE, history[-6:])

    # F. ALERTES
    alerts = []
    if divergence_msg: 
        alerts.append(divergence_msg)
    
    stress_factors = [(k, v['score'] if isinstance(v, dict) else v) for k, v in current['pillars'].items()]
    stress_factors.sort(key=lambda x: x[1])
    
    worst_1 = stress_factors[0]
    worst_2 = stress_factors[1]
    term_1 = SELDON_TERMS.get(worst_1[0], "Facteur Inconnu")
    term_2 = SELDON_TERMS.get(worst_2[0], "Facteur Inconnu")
    
    psi_base = 100 - new_score
    psi_boost = 0
    if worst_1[1] < 30: psi_boost += 10
    if worst_2[1] < 30: psi_boost += 10
    psi_total = min(99, psi_base + psi_boost)

    if new_score > 65:
        alerts.append("📅 HORIZON STABLE : Aucune convergence systémique immédiate.")
    else:
        alerts.append(f"📅 {crisis_year} : {term_1} catalyse {term_2}. Indice de tension de la chaîne causale : {psi_total}/100.")

    if current['pillars']['environnement']['score'] < 40: 
        alerts.append("⚠️ Ω_BIOSPHERE : Seuil critique atteint")
    if current['pillars']['geopolitique']['score'] < 35: 
        alerts.append("⚔️ Σ_CONFLICT : Tensions maximales")
    
    current['alerts'] = alerts
    save_json(CURRENT_STATE_FILE, current)

    # G. PROJECTIONS CONTRASTÉES
    projections = {"optimiste": [], "tendantielle": [], "pessimiste": []}
    uncertainty = (100 - current.get('model_accuracy', 96)) / 5

    for i in range(1, 11):
        y = str(int(current_year) + i)
        drift = -0.3 * i
        base = max(0, min(100, new_score + drift))

        if int(y) == crisis_year:
            base -= 6  # V2: choc étalé sur 2 ans
        elif int(y) == crisis_year + 1:
            base -= 6

        projections["tendantielle"].append({"year": y, "stability_index": round(base)})
        projections["optimiste"].append({"year": y, "stability_index": round(min(98, base + i * (2.5 + uncertainty)))})
        projections["pessimiste"].append({"year": y, "stability_index": round(max(3, base - i * (2.8 + uncertainty)))})

    save_json(PROJECTION_FILE, {"scenarios": projections})

    # H. ARCHIVAGE MENSUEL
    archive_monthly_snapshot(current)
    
    print("✅ Seldon V37 terminé.")

if __name__ == "__main__":
    update_seldon()
    
