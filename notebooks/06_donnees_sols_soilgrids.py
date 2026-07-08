import time
import requests
import pandas as pd
from pathlib import Path

data_processed = Path("data_processed")
data_processed.mkdir(exist_ok=True)

localites = [
    {"nom": "Adzope", "latitude": 6.1069, "longitude": -3.8619},
    {"nom": "Akoupe", "latitude": 6.3840, "longitude": -3.8870},
    {"nom": "Alepe", "latitude": 5.4960, "longitude": -3.6630},
    {"nom": "Yakasse-Attobrou", "latitude": 6.1810, "longitude": -3.6510},
]

proprietes = ["phh2o", "soc", "clay", "nitrogen", "cec"]
depth = "0-5cm"

def lire_valeur_soilgrids(lon, lat, propriete):
    url = "https://rest.isric.org/soilgrids/v2.0/properties/query"

    params = {
        "lon": lon,
        "lat": lat,
        "property": propriete,
        "depth": depth,
        "value": "mean",
    }

    for tentative in range(1, 4):
        try:
            print(f"  {propriete} - tentative {tentative}/3")
            response = requests.get(url, params=params, timeout=180)
            response.raise_for_status()
            data = response.json()

            layers = data.get("properties", {}).get("layers", [])
            for layer in layers:
                if layer.get("name") == propriete:
                    for d in layer.get("depths", []):
                        if d.get("label") == depth:
                            return d.get("values", {}).get("mean")

            return None

        except Exception as e:
            print(f"  Erreur pour {propriete} : {e}")
            if tentative < 3:
                print("  Nouvelle tentative dans 10 secondes...")
                time.sleep(10)

    return None

lignes = []

for loc in localites:
    print(f"Telechargement SoilGrids : {loc['nom']}")

    ligne = {
        "localite": loc["nom"],
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
    }

    for propriete in proprietes:
        ligne[f"{propriete}_{depth}"] = lire_valeur_soilgrids(
            loc["longitude"],
            loc["latitude"],
            propriete
        )

    lignes.append(ligne)

sols = pd.DataFrame(lignes)

print("Colonnes creees :")
print(sols.columns.tolist())

# Conversions SoilGrids vers des unites lisibles
sols["ph_moyen_0_5cm"] = sols["phh2o_0-5cm"] / 10
sols["carbone_organique_0_5cm"] = sols["soc_0-5cm"] / 10
sols["argile_0_5cm"] = sols["clay_0-5cm"] / 10
sols["azote_0_5cm"] = sols["nitrogen_0-5cm"] / 100
sols["cec_0_5cm"] = sols["cec_0-5cm"] / 10

def normaliser(serie):
    minimum = serie.min()
    maximum = serie.max()
    if maximum == minimum:
        return serie * 0
    return (serie - minimum) / (maximum - minimum)

sols["score_ph"] = 1 - abs(sols["ph_moyen_0_5cm"] - 6.2) / 2
sols["score_ph"] = sols["score_ph"].clip(0, 1)

sols["score_carbone"] = normaliser(sols["carbone_organique_0_5cm"])
sols["score_azote"] = normaliser(sols["azote_0_5cm"])
sols["score_cec"] = normaliser(sols["cec_0_5cm"])

sols["score_fertilite"] = (
    0.30 * sols["score_ph"]
    + 0.30 * sols["score_carbone"]
    + 0.20 * sols["score_azote"]
    + 0.20 * sols["score_cec"]
)

def classe_fertilite(score):
    if score < 0.33:
        return "Faible"
    elif score < 0.66:
        return "Moyenne"
    else:
        return "Bonne"

sols["classe_fertilite"] = sols["score_fertilite"].apply(classe_fertilite)

fichier_sols = data_processed / "sols_soilgrids_localites.csv"
sols.to_csv(fichier_sols, index=False, encoding="utf-8-sig")

print(f"Fichier sols cree : {fichier_sols}")
print("\nResume sols :")
print(sols[[
    "localite",
    "ph_moyen_0_5cm",
    "carbone_organique_0_5cm",
    "argile_0_5cm",
    "azote_0_5cm",
    "cec_0_5cm",
    "score_fertilite",
    "classe_fertilite"
]])