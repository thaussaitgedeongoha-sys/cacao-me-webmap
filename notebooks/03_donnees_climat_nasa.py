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

# Periode d'analyse : 10 dernieres annees completes
start = "20150101"
end = "20251231"

parametres = "PRECTOTCORR,T2M,T2M_MAX"

toutes_les_lignes = []

for loc in localites:
    print(f"Telechargement NASA POWER : {loc['nom']}")

    url = (
        "https://power.larc.nasa.gov/api/temporal/daily/point"
        f"?parameters={parametres}"
        "&community=AG"
        f"&longitude={loc['longitude']}"
        f"&latitude={loc['latitude']}"
        f"&start={start}"
        f"&end={end}"
        "&format=JSON"
        "&time-standard=UTC"
    )

    response = requests.get(url, timeout=120)
    response.raise_for_status()
    data = response.json()

    params = data["properties"]["parameter"]

    df = pd.DataFrame({
        "date": pd.to_datetime(list(params["PRECTOTCORR"].keys()), format="%Y%m%d"),
        "pluie_mm": list(params["PRECTOTCORR"].values()),
        "temperature_moyenne_c": list(params["T2M"].values()),
        "temperature_max_c": list(params["T2M_MAX"].values()),
    })

    df["localite"] = loc["nom"]
    df["latitude"] = loc["latitude"]
    df["longitude"] = loc["longitude"]
    df["annee"] = df["date"].dt.year

    toutes_les_lignes.append(df)

donnees_journalieres = pd.concat(toutes_les_lignes, ignore_index=True)

# Nettoyage des valeurs manquantes NASA POWER
donnees_journalieres = donnees_journalieres.replace(-999, pd.NA)

# Resume annuel par localite
resume_annuel = (
    donnees_journalieres
    .groupby(["localite", "latitude", "longitude", "annee"], as_index=False)
    .agg(
        pluie_annuelle_mm=("pluie_mm", "sum"),
        temperature_moyenne_c=("temperature_moyenne_c", "mean"),
        temperature_max_moyenne_c=("temperature_max_c", "mean"),
        jours_tres_chauds=("temperature_max_c", lambda x: (x > 32).sum()),
        jours_secs=("pluie_mm", lambda x: (x < 1).sum()),
    )
)

# Moyenne 2015-2025 par localite
resume_localite = (
    resume_annuel
    .groupby(["localite", "latitude", "longitude"], as_index=False)
    .agg(
        pluie_moyenne_annuelle_mm=("pluie_annuelle_mm", "mean"),
        temperature_moyenne_c=("temperature_moyenne_c", "mean"),
        temperature_max_moyenne_c=("temperature_max_moyenne_c", "mean"),
        jours_tres_chauds_moyens=("jours_tres_chauds", "mean"),
        jours_secs_moyens=("jours_secs", "mean"),
    )
)

fichier_journalier = data_processed / "climat_nasa_journalier_2015_2025.csv"
fichier_annuel = data_processed / "climat_nasa_annuel_2015_2025.csv"
fichier_localite = data_processed / "climat_nasa_resume_localites.csv"

donnees_journalieres.to_csv(fichier_journalier, index=False, encoding="utf-8-sig")
resume_annuel.to_csv(fichier_annuel, index=False, encoding="utf-8-sig")
resume_localite.to_csv(fichier_localite, index=False, encoding="utf-8-sig")

print(f"Fichier journalier cree : {fichier_journalier}")
print(f"Fichier annuel cree : {fichier_annuel}")
print(f"Fichier resume cree : {fichier_localite}")

print("\nResume par localite :")
print(resume_localite)