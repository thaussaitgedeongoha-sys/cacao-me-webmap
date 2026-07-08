import geopandas as gpd
import pandas as pd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)
sols = pd.read_csv(data_processed / "sols_soilgrids_localites.csv")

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

def couleur_fertilite(classe):
    if classe == "Faible":
        return "#d7191c"
    elif classe == "Moyenne":
        return "#fdae61"
    return "#2ca25f"

for _, row in sols.iterrows():
    classe = row["classe_fertilite"]
    couleur = couleur_fertilite(classe)
    score100 = row["score_fertilite"] * 100

    popup_html = f"""
    <div style="font-family: Arial; width: 290px;">
        <h3 style="margin-bottom: 6px; color: #1b4332;">{row['localite']}</h3>
        <b>Classe de fertilite :</b> {classe}<br>
        <b>Score :</b> {score100:.1f} / 100<br>
        <hr>
        <b>pH moyen 0-5 cm :</b> {row['ph_moyen_0_5cm']:.2f}<br>
        <b>Carbone organique :</b> {row['carbone_organique_0_5cm']:.1f} g/kg<br>
        <b>Argile :</b> {row['argile_0_5cm']:.1f} %<br>
        <b>Azote :</b> {row['azote_0_5cm']:.2f} g/kg<br>
        <b>CEC :</b> {row['cec_0_5cm']:.1f} cmol(+)/kg<br>
        <hr>
        <span style="font-size: 12px; color: #555;">
            Donnees temporaires structurees pour prototype.
            A remplacer par SoilGrids lorsque le service sera disponible.
        </span>
    </div>
    """

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=12 + score100 / 10,
        color="#333333",
        weight=1,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.85,
        tooltip=f"{row['localite']} - fertilite {classe} ({score100:.0f}/100)",
        popup=folium.Popup(popup_html, max_width=330)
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
        Fertilite des sols et contraintes potentielles pour le cacao - La Me
    </div>
    <div style="font-size: 13px; color: #555;">
        pH, carbone organique, argile, azote et CEC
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
        Classe de fertilite
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#d7191c;margin-right:6px;"></span>Faible</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#fdae61;margin-right:6px;"></span>Moyenne</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2ca25f;margin-right:6px;"></span>Bonne</div>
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
    max-width: 330px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
">
    <b>Note</b><br>
    Cette carte est un prototype. Les valeurs de sols actuelles sont temporaires.
    Elles seront remplacees par des donnees SoilGrids ou des analyses terrain.
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))
m.get_root().html.add_child(Element(note_html))

folium.LayerControl().add_to(m)

sortie_html = web / "carte_fertilite_sols_la_me.html"
m.save(sortie_html)

print(f"Carte fertilite sols creee : {sortie_html}")