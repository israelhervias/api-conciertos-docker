import json
import os
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pandas as pd
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8080").rstrip("/")


def consultar_api(datos=None):
    peticion = Request(
        f"{API_URL}/conciertos",
        data=json.dumps(datos).encode("utf-8") if datos is not None else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(peticion, timeout=5) as respuesta:
            return json.load(respuesta)
    except HTTPError as error:
        raise RuntimeError(f"La API devolvió un error HTTP {error.code}.") from error
    except (URLError, TimeoutError, ValueError) as error:
        raise RuntimeError("No se pudo obtener una respuesta válida de la API.") from error


def formulario_concierto():
    with st.form("nuevo_concierto", clear_on_submit=False):
        nombre = st.text_input("Nombre", max_chars=100)
        descripcion = st.text_area("Descripción", max_chars=350)
        concierto, venta = st.columns(2)
        with concierto:
            dia = st.date_input("Fecha del concierto", value=None)
            hora = st.time_input("Hora del concierto", value=None, step=60)
        with venta:
            dia_venta = st.date_input("Fecha de apertura de venta", value=None)
            hora_venta = st.time_input("Hora de apertura de venta", value=None, step=60)
        entradas = st.number_input("Entradas en venta", min_value=0, max_value=2_147_483_647, step=1)
        guardar = st.form_submit_button("Guardar concierto", type="primary")

    if not guardar:
        return
    if not nombre.strip() or None in (dia, hora, dia_venta, hora_venta):
        st.warning("Completa el nombre y ambas fechas con sus horas.")
        return

    fecha = datetime.combine(dia, hora)
    apertura = datetime.combine(dia_venta, hora_venta)
    if apertura > fecha:
        st.warning("La venta debe abrir como máximo en la fecha y hora del concierto.")
        return

    try:
        creado = consultar_api({
            "nombre": nombre.strip(),
            "descripcion": descripcion.strip(),
            "fecha": fecha.isoformat(),
            "fecha_apertura_venta": apertura.isoformat(),
            "entradas_en_venta": entradas,
        })
    except RuntimeError as error:
        st.error(str(error))
        return
    st.success(f"Concierto guardado con ID {creado['id']}.")


def mostrar_analitica():
    st.button("Actualizar datos")
    try:
        conciertos = consultar_api()["conciertos"]
    except RuntimeError as error:
        st.error(str(error))
        return
    if not conciertos:
        st.info("Añade un concierto para empezar a ver los datos.")
        return

    datos = pd.DataFrame(conciertos)
    datos["Mes"] = datos["fecha"].str.slice(0, 7)
    meses = sorted(datos["Mes"].unique())
    periodo = st.selectbox("Mes del concierto", ["Todos los meses", *meses])
    if periodo != "Todos los meses":
        datos = datos.loc[datos["Mes"] == periodo]

    total, entradas, media = st.columns(3)
    total.metric("Conciertos", len(datos))
    entradas.metric("Entradas en venta", int(datos["entradas_en_venta"].sum()))
    media.metric("Media de entradas por concierto", round(datos["entradas_en_venta"].mean(), 1))

    mensual = datos.groupby("Mes").agg(
        Conciertos=("id", "size"),
        Entradas=("entradas_en_venta", "sum"),
    )
    izquierda, derecha = st.columns(2)
    with izquierda:
        st.subheader("Conciertos por mes")
        st.bar_chart(mensual["Conciertos"], x_label="Mes", y_label="Conciertos")
    with derecha:
        st.subheader("Entradas en venta por mes")
        st.bar_chart(mensual["Entradas"], x_label="Mes", y_label="Entradas")

    st.subheader("Conciertos registrados")
    columnas = {
        "id": "ID",
        "nombre": "Nombre",
        "descripcion": "Descripción",
        "fecha": "Fecha del concierto",
        "fecha_apertura_venta": "Apertura de venta",
        "entradas_en_venta": "Entradas en venta",
    }
    st.dataframe(
        datos[list(columnas)].rename(columns=columnas),
        hide_index=True,
        width="stretch",
    )


st.set_page_config(page_title="Conciertos", layout="wide")
st.title("Panel de conciertos")
alta, analitica = st.tabs(["Nuevo concierto", "Analítica"])
with alta:
    formulario_concierto()
with analitica:
    mostrar_analitica()
