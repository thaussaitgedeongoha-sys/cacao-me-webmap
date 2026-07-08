import geopandas as gpd
import pandas as pd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)
climat = pd.read_csv(data_processed / "risque_climatique_cacao_localites.csv")
sols = pd.read_csv(data_processed / "sols_soilgrids_localites.csv")
orpaillage = pd.read_csv(data_processed / "orpaillage_pression_potentielle.csv")

# Fusion climat + sols par localite
synthese = climat.merge(
    sols[["localite", "score_fertilite", "classe_fertilite"]],
    on="localite",
    how="left"
)

# Plus la fertilite est faible, plus le risque sol augmente
synthese["score_risque_sol"] = 1 - synthese["score_fertilite"]

# Score orpaillage approximatif par localite :
# on associe les niveaux de pression potentielle aux secteurs proches des localites.
pression_par_localite = {
    "Adzope": "Faible",
    "Akoupe": "Eleve",
    "Alepe": "Moyen",
    "Yakasse-Attobrou": "Moyen",
}

def score_orpaillage(niveau):
    if niveau == "Faible":
        return 0.25
    elif niveau == "Moyen":
        return 0.60
    return 0.90

synthese["pression_orpaillage"] = synthese["localite"].map(pression_par_localite)
synthese["score_orpaillage"] = synthese["pression_orpaillage"].apply(score_orpaillage)

# Indice global exploratoire
synthese["score_risque_global"] = (
    0.40 * synthese["score_risque_climatique"]
    + 0.30 * synthese["score_risque_sol"]
    + 0.30 * synthese["score_orpaillage"]
)

def classe_risque_global(score):
    if score < 0.33:
        return "Faible"
    elif score < 0.66:
        return "Moyen"
    return "Eleve"

def couleur_risque(classe):
    if classe == "Faible":
        return "#2ca25f"
    elif classe == "Moyen":
        return "#fdae61"
    return "#d7191c"

synthese["classe_risque_global"] = synthese["score_risque_global"].apply(classe_risque_global)

fichier_synthese = data_processed / "synthese_risque_cacao_localites.csv"
synthese.to_csv(fichier_synthese, index=False, encoding="utf-8-sig")

centre = la_me.geometry.union_all().centroid

m = folium.Map(
    location=[centre.y, centre.x],
    zoom_start=9,
    tiles="CartoDB positron",
    control_scale=True
)

folium.GeoJson(
    la_me,
    name="Region de La Me",
    style_function=lambda feature: {
        "fillColor": "#74c476",
        "color": "#005a32",
        "weight": 3,
        "fillOpacity": 0.15,
    }
).add_to(m)

# Couche synthese
for _, row in synthese.iterrows():
    classe = row["classe_risque_global"]
    couleur = couleur_risque(classe)
    score100 = row["score_risque_global"] * 100

    popup_html = f"""
    <div style="font-family: Arial; width: 330px;">
        <h3 style="margin-bottom: 6px; color: #1b4332;">{row['localite']}</h3>
        <b>Risque global cacao :</b> {classe}<br>
        <b>Score global :</b> {score100:.1f} / 100<br>
        <hr>
        <b>Risque climatique :</b> {row['classe_risque_climatique']} ({row['score_risque_climatique']*100:.1f}/100)<br>
        <b>Fertilite des sols :</b> {row['classe_fertilite']} ({row['score_fertilite']*100:.1f}/100)<br>
        <b>Pression potentielle orpaillage :</b> {row['pression_orpaillage']} ({row['score_orpaillage']*100:.1f}/100)<br>
        <hr>
        <b>Pluie moyenne :</b> {row['pluie_moyenne_annuelle_mm']:.1f} mm/an<br>
        <b>Jours tres chauds :</b> {row['jours_tres_chauds_moyens']:.0f} jours/an<br>
        <b>Jours secs :</b> {row['jours_secs_moyens']:.0f} jours/an<br>
        <hr>
        <span style="font-size: 12px; color: #555;">
            Indice exploratoire. Les donnees sols et orpaillage doivent etre remplacees ou validees
            par SoilGrids, imagerie satellite, enquetes terrain et donnees de rendement cacao.
        </span>
    </div>
    """

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=13 + score100 / 7,
        color="#333333",
        weight=1,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.85,
        tooltip=f"{row['localite']} - risque global {classe} ({score100:.0f}/100)",
        popup=folium.Popup(popup_html, max_width=360)
    ).add_to(m)

# Couche orpaillage optionnelle
orpaillage_layer = folium.FeatureGroup(name="Pression potentielle orpaillage", show=False)

for _, row in orpaillage.iterrows():
    niveau = row["niveau_pression"]
    couleur = couleur_risque("Faible" if niveau == "Faible" else "Moyen" if niveau == "Moyen" else "Eleve")

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=9,
        color="#5a1a1a",
        weight=2,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.65,
        tooltip=f"{row['zone']} - {niveau}",
        popup=folium.Popup(
            f"<b>{row['zone']}</b><br>Pression potentielle : {niveau}<br>{row['description']}",
            max_width=300
        )
    ).add_to(orpaillage_layer)

orpaillage_layer.add_to(m)

bounds = la_me.total_bounds
m.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])

title_html = """
<div style="position: fixed; top: 15px; left: 70px; z-index: 9999;
background: white; padding: 12px 16px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <div style="font-size: 18px; font-weight: bold; color: #1b4332;">
        Synthese multi-risques pour la production de cacao - La Me
    </div>
    <div style="font-size: 13px; color: #555;">
        Climat, fertilite des sols et pression potentielle de l'orpaillage
    </div>
</div>
"""

legend_html = """
<div style="position: fixed; bottom: 30px; left: 30px; z-index: 9999;
background: white; padding: 12px 14px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; font-size: 13px;
box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <div style="font-weight: bold; margin-bottom: 8px; color: #1b4332;">
        Risque global cacao
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2ca25f;margin-right:6px;"></span>Faible</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#fdae61;margin-right:6px;"></span>Moyen</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#d7191c;margin-right:6px;"></span>Eleve</div>
    <div style="margin-top:8px;color:#555;">La taille du cercle augmente avec le score global.</div>
</div>
"""

note_html = """
<div style="position: fixed; bottom: 30px; right: 30px; z-index: 9999;
background: white; padding: 12px 14px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; font-size: 12px; max-width: 380px;
box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <b>Note methodologique</b><br>
    Cette carte est une synthese exploratoire. Elle ne prouve pas une baisse de rendement.
    Elle sert a identifier les zones prioritaires pour collecter des donnees de rendement,
    valider les sols, analyser les images satellites et verifier les pressions d'orpaillage.
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))
m.get_root().html.add_child(Element(note_html))

folium.LayerControl(collapsed=False).add_to(m)

sortie_html = web / "carte_synthese_risque_cacao_la_me.html"
m.save(sortie_html)

print(f"Fichier synthese cree : {fichier_synthese}")
print(f"Carte synthese creee : {sortie_html}")

print("\nClassement synthese :")
print(synthese[[
    "localite",
    "score_risque_global",
    "classe_risque_global",
    "classe_risque_climatique",
    "classe_fertilite",
    "pression_orpaillage"
]])