import geopandas as gpd
import folium
from pathlib import Path

data_processed = Path("data_processed")
web = Path("web")

data_processed.mkdir(exist_ok=True)
web.mkdir(exist_ok=True)

url_regions = "https://geodata.ucdavis.edu/gadm/gadm4.1/json/gadm41_CIV_2.json"

print("Telechargement des limites administratives...")
regions = gpd.read_file(url_regions)

print("Regions trouvees :")
print(regions["NAME_2"].sort_values().unique())

la_me = regions[regions["NAME_2"].str.contains("Mé|Me", case=False, na=False)]

if la_me.empty:
    raise ValueError("La region de la Me n'a pas ete trouvee.")

sortie_geojson = data_processed / "la_me_region.geojson"
la_me.to_file(sortie_geojson, driver="GeoJSON")

print(f"Fichier cree : {sortie_geojson}")

la_me = la_me.to_crs(epsg=4326)

centre = la_me.geometry.union_all().centroid
latitude = centre.y
longitude = centre.x

m = folium.Map(
    location=[latitude, longitude],
    zoom_start=9,
    tiles="OpenStreetMap"
)

folium.GeoJson(
    la_me,
    name="Region de la Me",
    style_function=lambda feature: {
        "fillColor": "#2ca25f",
        "color": "#005a32",
        "weight": 2,
        "fillOpacity": 0.35,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["NAME_2"],
        aliases=["Region :"]
    )
).add_to(m)

folium.LayerControl().add_to(m)

sortie_html = web / "carte_la_me.html"
m.save(sortie_html)

print(f"Carte creee : {sortie_html}")
print("Tu peux maintenant ouvrir web/carte_la_me.html dans ton navigateur.")