import numpy as np
import pandas as pd
import streamlit as st

# --- Configuración de la página ---
st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", page_icon="🏫", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

ROJO = "#E0312B"
VERDE = "#2DA44E"
AZUL = "#1F6FE5"
AMARILLO = "#F5C518"
RADIO_TIERRA_KM = 6371


# --- Carga de datos (se lee una sola vez y queda en caché) ---
@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    preparatorias = pd.read_csv("preparatorias_yucatan.csv")
    localidades["etiqueta"] = localidades["localidad"] + ", " + localidades["municipio"]
    return localidades, preparatorias


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta sobre la Tierra, en km. Acepta columnas completas."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


localidades, preparatorias = cargar_datos()

# --- Controles ---
radio_km = st.slider("Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5)

candidatas = localidades[localidades["poblacion"] >= 200].sort_values("etiqueta")
etiqueta = st.selectbox("¿En qué localidad pongo la prepa nueva?", candidatas["etiqueta"])
nueva = candidatas[candidatas["etiqueta"] == etiqueta].iloc[0]

# --- Distancias con la prepa nueva ---
km_nueva = haversine_km(localidades["lat"], localidades["lon"], nueva["lat"], nueva["lon"])
km_despues = np.minimum(localidades["km_prepa"], km_nueva)

lejos_hoy = localidades["km_prepa"] > radio_km
lejos_despues = km_despues > radio_km
acercadas = lejos_hoy & ~lejos_despues

jovenes_hoy = int(np.sum(localidades.loc[lejos_hoy, "jovenes_15a17"]))
jovenes_despues = int(np.sum(localidades.loc[lejos_despues, "jovenes_15a17"]))

# --- Resumen ---
col1, col2, col3 = st.columns(3)
col1.metric(f"Jóvenes de 15 a 17 años a más de {radio_km} km hoy", f"{jovenes_hoy:,}")
col2.metric("Jóvenes lejos con la prepa nueva", f"{jovenes_despues:,}")
col3.metric("Jóvenes que acercaste", f"{jovenes_hoy - jovenes_despues:,}")

# --- Un solo DataFrame para el mapa, con una columna de color ---
# El orden importa: lo que va al final se dibuja encima.
puntos = pd.concat(
    [
        localidades.loc[lejos_despues, ["lat", "lon"]].assign(color=ROJO, tamano=300),
        localidades.loc[acercadas, ["lat", "lon"]].assign(color=VERDE, tamano=300),
        preparatorias[["lat", "lon"]].assign(color=AZUL, tamano=300),
        pd.DataFrame({"lat": [nueva["lat"]], "lon": [nueva["lon"]], "color": [AMARILLO], "tamano": [900]}),
    ],
    ignore_index=True,
)

# --- Mapa y leyenda ---
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")


def muestra(color, texto):
    return (
        f'<span style="display:inline-block;width:12px;height:12px;border-radius:50%;'
        f'background:{color};margin:0 6px 0 16px;vertical-align:middle"></span>{texto}'
    )


st.markdown(
    muestra(ROJO, f"Siguen a más de {radio_km} km")
    + muestra(VERDE, "Acercadas por la prepa nueva")
    + muestra(AZUL, "Preparatorias actuales")
    + muestra(AMARILLO, "Prepa nueva"),
    unsafe_allow_html=True,
)
st.caption("Distancias en línea recta.")


