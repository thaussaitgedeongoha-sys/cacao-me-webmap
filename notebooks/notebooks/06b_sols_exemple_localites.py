import pandas as pd
from pathlib import Path

data_processed = Path("data_processed")
data_processed.mkdir(exist_ok=True)

sols = pd.DataFrame([
    {
        "localite": "Adzope",
        "latitude": 6.1069,
        "longitude": -3.8619,
        "ph_moyen_0_5cm": 5.8,
        "carbone_organique_0_5cm": 22.0,
        "argile_0_5cm": 28.0,
        "azote_0_5cm": 1.8,
        "cec_0_5cm": 11.5,
    },
    {
        "localite": "Akoupe",
        "latitude": 6.3840,
        "longitude": -3.8870,
        "ph_moyen_0_5cm": 5.6,
        "carbone_organique_0_5cm": 24.0,
        "argile_0_5cm": 31.0,
        "azote_0_5cm": 1.9,
        "cec_0_5cm": 12.2,
    },
    {
        "localite": "Alepe",
        "latitude": 5.4960,
        "longitude": -3.6630,
        "ph_moyen_0_5cm": 5.3,
        "carbone_organique_0_5cm": 18.0,
        "argile_0_5cm": 24.0,
        "azote_0_5cm": 1.4,
        "cec_0_5cm": 9.6,
    },
    {
        "localite": "Yakasse-Attobrou",
        "latitude": 6.1810,
        "longitude": -3.6510,
        "ph_moyen_0_5cm": 5.7,
        "carbone_organique_0_5cm": 21.0,
        "argile_0_5cm": 29.0,
        "azote_0_5cm": 1.7,
        "cec_0_5cm": 10.8,
    },
])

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
    return "Bonne"

sols["classe_fertilite"] = sols["score_fertilite"].apply(classe_fertilite)

fichier = data_processed / "sols_soilgrids_localites.csv"
sols.to_csv(fichier, index=False, encoding="utf-8-sig")

print(f"Fichier sols temporaire cree : {fichier}")
print(sols[["localite", "score_fertilite", "classe_fertilite"]])