import geopandas as gpd
import pandas as pd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)
climat = pd.read_csv(data_processed / "climat_nasa_resume_localites.csv")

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
        "fillOpacity": 0.25,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME_2"],
        aliases=["Region :"]
    )
).add_to(m)

def couleur_chaleur(jours_tres_chauds):
    if jours_tres_chauds < 50:
        return "#2b83ba"
    elif jours_tres_chauds < 90:
        return "#abdda4"
    elif jours_tres_chauds < 120:
        return "#fdae61"
    else:
        return "#d7191c"

for _, row in climat.iterrows():
    couleur = couleur_chaleur(row["jours_tres_chauds_moyens"])

    popup_html = f"""
    <div style="font-family: Arial; width: 260px;">
        <h3 style="margin-bottom: 6px; color: #1b4332;">{row['localite']}</h3>
        <b>Pluie moyenne annuelle :</b> {row['pluie_moyenne_annuelle_mm']:.1f} mm<br>
        <b>Temperature moyenne :</b> {row['temperature_moyenne_c']:.1f} °C<br>
        <b>Temperature max moyenne :</b> {row['temperature_max_moyenne_c']:.1f} °C<br>
        <b>Jours tres chauds/an :</b> {row['jours_tres_chauds_moyens']:.0f}<br>
        <b>Jours secs/an :</b> {row['jours_secs_moyens']:.0f}<br>
        <hr>
        <span style="font-size: 12px; color: #555;">
            Source : NASA POWER, moyenne 2015-2025.
        </span>
    </div>
    """

    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=9 + row["jours_tres_chauds_moyens"] / 20,
        color="#333333",
        weight=1,
        fill=True,
        fill_color=couleur,
        fill_opacity=0.85,
        tooltip=f"{row['localite']} - {row['jours_tres_chauds_moyens']:.0f} jours tres chauds/an",
        popup=folium.Popup(popup_html, max_width=300)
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
        Contraintes climatiques dans la region de La Me
    </div>
    <div style="font-size: 13px; color: #555;">
        Pluie, temperature et jours tres chauds - NASA POWER 2015-2025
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
        Jours tres chauds par an
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2b83ba;margin-right:6px;"></span>Moins de 50</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#abdda4;margin-right:6px;"></span>50 a 89</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#fdae61;margin-right:6px;"></span>90 a 119</div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#d7191c;margin-right:6px;"></span>120 et plus</div>
    <div style="margin-top:8px;color:#555;">La taille du cercle augmente avec la chaleur.</div>
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))

folium.LayerControl().add_to(m)

sortie_html = web / "carte_climat_la_me.html"
m.save(sortie_html)

print(f"Carte climatique creee : {sortie_html}")