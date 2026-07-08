import geopandas as gpd
import pandas as pd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)
climat = pd.read_csv(data_processed / "climat_nasa_resume_localites.csv")

def normaliser(serie):
    minimum = serie.min()
    maximum = serie.max()
    if maximum == minimum:
        return serie * 0
    return (serie - minimum) / (maximum - minimum)

# Plus il y a de jours tres chauds et secs, plus le risque augmente.
climat["score_chaleur"] = normaliser(climat["jours_tres_chauds_moyens"])
climat["score_secheresse"] = normaliser(climat["jours_secs_moyens"])

# Pour la pluie, on suppose ici que trop peu de pluie augmente le risque.
# Cette approche sera raffinee plus tard avec les besoins agroclimatiques du cacao.
climat["score_pluie_defavorable"] = 1 - normaliser(climat["pluie_moyenne_annuelle_mm"])

climat["score_risque_climatique"] = (
    0.45 * climat["score_chaleur"]
    + 0.35 * climat["score_secheresse"]
    + 0.20 * climat["score_pluie_defavorable"]
)

def classe_risque(score):
    if score < 0.33:
        return "Faible"
    elif score < 0.66:
        return "Moyen"
    else:
        return "Eleve"

def couleur_risque(classe):
    if classe == "Faible":
        return "#2ca25f"
    elif classe == "Moyen":
        return "#fdae61"
    else:
        return "#d7191c"

climat["classe_risque_climatique"] = climat["score_risque_climatique"].apply(classe_risque)

fichier_risque = data_processed / "risque_climatique_cacao_localites.csv"
climat.to_csv(fichier_risque, index=False, encoding="utf-8-sig")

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
        "fillOpacity": 0.18,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME_2"],
        aliases=["Region :"]
    )
).add_to(m)

for _, row in climat.iterrows():
    classe = row["classe_risque_climatique"]
    couleur = couleur_risque(classe)
    score100 = row["score_risque_climatique"] * 100

    popup_html = f"""
    <div style="font-family: Arial; width: 280px;">
        <h3 style="margin-bottom: 6px; color: #1b4332;">{row['localite']}</h3>
        <b>Risque climatique cacao :</b> {classe}<br>
        <b>Score :</b> {score100:.1f} / 100<br>
        <hr>
        <b>Pluie moyenne annuelle :</b> {row['pluie_moyenne_annuelle_mm']:.1f} mm<br>
        <b>Temperature moyenne :</b> {row['temperature_moyenne_c']:.1f} °C<br>
        <b>Temperature max moyenne :</b> {row['temperature_max_moyenne_c']:.1f} °C<br>
        <b>Jours tres chauds/an :</b> {row['jours_tres_chauds_moyens']:.0f}<br>
        <b>Jours secs/an :</b> {row['jours_secs_moyens']:.0f}<br>
        <hr>
        <span style="font-size: 12px; color: #555;">
            Indice exploratoire base sur NASA POWER 2015-2025.
            A valider avec des donnees de rendement et des observations terrain.
        </span>
    </div>
    """

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=12 + score100 / 8,
        color="#333333",
        weight=1,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.85,
        tooltip=f"{row['localite']} - Risque {classe} ({score100:.0f}/100)",
        popup=folium.Popup(popup_html, max_width=320)
    ).add_to(m)

bounds = la_me.total_bounds
m.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])

title_html = """
<div style="
    position: fixed;
    top: 15px;
    left: 70px;
    z-index: 9999;
    background: white;
    padding: 12px 16px;
    border: 1px solid #cccccc;
    border-radius: 6px;
    font-family: Arial, sans-serif;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
">
    <div style="font-size: 18px; font-weight: bold; color: #1b4332;">
        Risque climatique pour la production de cacao - La Me
    </div>
    <div style="font-size: 13px; color: #555;">
        Indice exploratoire : chaleur, jours secs et pluie moyenne
    </div>
</div>
"""

legend_html = """
<div style="
    position: fixed;
    bottom: 30px;
    left: 30px;
    z-index: 9999;
    background: white;
    padding: 12px 14px;
    border: 1px solid #cccccc;
    border-radius: 6px;
    font-family: Arial, sans-serif;
    font-size: 13px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
">
    <div style="font-weight: bold; margin-bottom: 8px; color: #1b4332;">
        Risque climatique cacao
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2ca25f;margin-right:6px;"></span>Faible</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#fdae61;margin-right:6px;"></span>Moyen</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#d7191c;margin-right:6px;"></span>Eleve</div>
    <div style="margin-top:8px;color:#555;">La taille du cercle augmente avec le score.</div>
</div>
"""

note_html = """
<div style="
    position: fixed;
    bottom: 30px;
    right: 30px;
    z-index: 9999;
    background: white;
    padding: 12px 14px;
    border: 1px solid #cccccc;
    border-radius: 6px;
    font-family: Arial, sans-serif;
    font-size: 12px;
    max-width: 320px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
">
    <b>Note methodologique</b><br>
    Cet indice est exploratoire. Il sert a comparer les localites entre elles.
    Il devra etre croise avec les donnees de rendement cacao, sols, engrais et orpaillage.
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))
m.get_root().html.add_child(Element(note_html))

folium.LayerControl().add_to(m)

sortie_html = web / "carte_risque_climatique_cacao.html"
m.save(sortie_html)

print(f"Fichier risque cree : {fichier_risque}")
print(f"Carte risque climatique creee : {sortie_html}")

print("\nClassement du risque climatique :")
print(climat[["localite", "score_risque_climatique", "classe_risque_climatique"]])