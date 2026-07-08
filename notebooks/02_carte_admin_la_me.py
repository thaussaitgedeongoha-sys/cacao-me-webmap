import geopandas as gpd
import folium
from pathlib import Path
from branca.element import Element

data_processed = Path("data_processed")
web = Path("web")

la_me = gpd.read_file(data_processed / "la_me_region.geojson").to_crs(epsg=4326)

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
        "fillColor": "#2ca25f",
        "color": "#005a32",
        "weight": 3,
        "fillOpacity": 0.35,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME_2"],
        aliases=["Region :"]
    )
).add_to(m)

# Points indicatifs des principaux departements / localites
lieux = [
    ("Adzope", 6.1069, -3.8619),
    ("Akoupe", 6.3840, -3.8870),
    ("Alepe", 5.4960, -3.6630),
    ("Yakasse-Attobrou", 6.1810, -3.6510),
]

for nom, lat, lon in lieux:
    folium.Marker(
        location=[lat, lon],
        popup=nom,
        tooltip=nom,
        icon=folium.Icon(color="green", icon="info-sign")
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
        Region de La Me - base cartographique
    </div>
    <div style="font-size: 13px; color: #555;">
        Projet cacao, climat, sols et orpaillage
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
        Lecture de la carte
    </div>
    <div><span style="display:inline-block;width:14px;height:14px;background:#2ca25f;margin-right:6px;"></span>Region de La Me</div>
    <div><span style="display:inline-block;width:14px;height:14px;border:2px solid #005a32;margin-right:6px;"></span>Limite regionale</div>
    <div style="margin-top:8px;color:#555;">Les marqueurs indiquent les principales localites.</div>
</div>
"""

m.get_root().html.add_child(Element(title_html))
m.get_root().html.add_child(Element(legend_html))

folium.LayerControl().add_to(m)

sortie_html = web / "carte_admin_la_me.html"
m.save(sortie_html)

print(f"Carte creee : {sortie_html}")