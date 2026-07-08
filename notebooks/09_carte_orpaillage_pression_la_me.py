import geopandas as gpd
import pandas as pd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)
orpaillage = pd.read_csv(data_processed / "orpaillage_pression_potentielle.csv")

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

def couleur_pression(niveau):
    if niveau == "Faible":
        return "#2ca25f"
    elif niveau == "Moyen":
        return "#fdae61"
    return "#d7191c"

for _, row in orpaillage.iterrows():
    couleur = couleur_pression(row["niveau_pression"])

    popup_html = f"""
    <div style="font-family: Arial; width: 280px;">
        <h3 style="margin-bottom: 6px; color: #5a1a1a;">{row['zone']}</h3>
        <b>Niveau de pression potentielle :</b> {row['niveau_pression']}<br>
        <hr>
        {row['description']}
        <hr>
        <span style="font-size: 12px; color: #555;">
            Donnee exploratoire non confirmee. Validation terrain ou satellite necessaire.
        </span>
    </div>
    """

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=16,
        color="#333333",
        weight=1,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.85,
        tooltip=f"{row['zone']} - pression {row['niveau_pression']}",
        popup=folium.Popup(popup_html, max_width=320)
    ).add_to(m)

bounds = la_me.total_bounds
m.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])

title_html = """
<div style="position: fixed; top: 15px; left: 70px; z-index: 9999;
background: white; padding: 12px 16px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <div style="font-size: 18px; font-weight: bold; color: #5a1a1a;">
        Pression potentielle de l'orpaillage clandestin - La Me
    </div>
    <div style="font-size: 13px; color: #555;">
        Couche exploratoire a verifier par terrain, rapports et imagerie satellite
    </div>
</div>
"""

legend_html = """
<div style="position: fixed; bottom: 30px; left: 30px; z-index: 9999;
background: white; padding: 12px 14px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; font-size: 13px;
box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <div style="font-weight: bold; margin-bottom: 8px; color: #5a1a1a;">
        Pression potentielle
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2ca25f;margin-right:6px;"></span>Faible</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#fdae61;margin-right:6px;"></span>Moyenne</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#d7191c;margin-right:6px;"></span>Elevee</div>
</div>
"""

note_html = """
<div style="position: fixed; bottom: 30px; right: 30px; z-index: 9999;
background: white; padding: 12px 14px; border: 1px solid #cccccc;
border-radius: 6px; font-family: Arial; font-size: 12px; max-width: 350px;
box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
    <b>Note methodologique</b><br>
    Cette couche ne represente pas des sites confirmes.
    Elle sert a preparer l'analyse : verification terrain, images Sentinel,
    proximite des cours d'eau et comparaison avec les zones cacao.
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))
m.get_root().html.add_child(Element(note_html))

folium.LayerControl().add_to(m)

sortie_html = web / "carte_orpaillage_pression_la_me.html"
m.save(sortie_html)

print(f"Carte orpaillage creee : {sortie_html}")