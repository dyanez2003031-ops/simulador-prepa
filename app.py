import numpy as np
import pandas as pd
import streamlit as st

# --- Configuración de la página ---
st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", page_icon="🏫", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

UMBRAL_KM = 5
ROJO = "#E0312B"
AZUL = "#1F6FE5"


# --- Carga de datos (se lee una sola vez y queda en caché) ---
@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    preparatorias = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, preparatorias


localidades, preparatorias = cargar_datos()

# --- Localidades lejos de una prepa ---
lejanas = localidades[localidades["km_prepa"] > UMBRAL_KM]

# --- Un solo DataFrame para el mapa, con una columna de color ---
puntos_lejanas = lejanas[["lat", "lon"]].assign(color=ROJO, tamano=300)
puntos_prepas = preparatorias[["lat", "lon"]].assign(color=AZUL, tamano=300)
puntos = pd.concat([puntos_lejanas, puntos_prepas], ignore_index=True)

# --- Resumen ---
col1, col2, col3 = st.columns(3)
col1.metric(f"Localidades a más de {UMBRAL_KM} km", f"{len(lejanas):,}")
col2.metric("Jóvenes de 15 a 17 años en ellas", f"{int(np.sum(lejanas['jovenes_15a17'])):,}")
col3.metric("Preparatorias registradas", f"{len(preparatorias):,}")

# --- Mapa ---
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
st.caption(
    f"🔴 Localidades a más de {UMBRAL_KM} km de la preparatoria más cercana · "
    "🔵 Preparatorias. Distancias en línea recta."
)
