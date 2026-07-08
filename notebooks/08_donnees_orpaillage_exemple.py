import pandas as pd
from pathlib import Path

data_processed = Path("data_processed")
data_processed.mkdir(exist_ok=True)

orpaillage = pd.DataFrame([
    {
        "zone": "Secteur nord-ouest Akoupe",
        "latitude": 6.46,
        "longitude": -3.98,
        "niveau_pression": "Eleve",
        "description": "Zone indicative a verifier par imagerie satellite ou enquete terrain.",
    },
    {
        "zone": "Secteur est Yakasse-Attobrou",
        "latitude": 6.19,
        "longitude": -3.50,
        "niveau_pression": "Moyen",
        "description": "Hypothese de pression potentielle proche de zones agricoles.",
    },
    {
        "zone": "Secteur sud Alepe",
        "latitude": 5.42,
        "longitude": -3.60,
        "niveau_pression": "Moyen",
        "description": "Zone indicative a croiser avec cours d'eau et changements de vegetation.",
    },
    {
        "zone": "Secteur centre Adzope",
        "latitude": 6.02,
        "longitude": -3.78,
        "niveau_pression": "Faible",
        "description": "Point de controle exploratoire, non confirme.",
    },
])

fichier = data_processed / "orpaillage_pression_potentielle.csv"
orpaillage.to_csv(fichier, index=False, encoding="utf-8-sig")

print(f"Fichier orpaillage cree : {fichier}")
print(orpaillage)