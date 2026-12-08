import uuid
import logging

def registrar_memoria(etapa):
    try:
        with open("/proc/self/status", encoding="utf-8") as archivo:
            rss = next(l.strip() for l in archivo if l.startswith("VmRSS:"))
        logging.getLogger("casanova").warning("Memoria %s: %s", etapa, rss)
    except (OSError, StopIteration):
        pass

import html
import streamlit.components.v1 as components
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests
import re
import unicodedata

from io import BytesIO
from datetime import date, datetime
from supabase import create_client

# =====================================
# CONFIGURACIÓN
# =====================================

from pathlib import Path

LOGO_CASANOVA = Path(__file__).resolve().parent / "logo.png"

st.set_page_config(
    page_title="Casanova CheckList",
    page_icon="🚗",
    layout="wide"
)

API_URL = "http://186.96.185.112:4000/api/logUnits/flotaVehicular/download"

COLUMNAS = [
    "Linea",
    "Version",
    "Modelo",
    "Serie",
    "Placa",
    "Fecha Compra",
    "Unidad de Negocio",
    "Nombre Cliente",
    "Almacen"
]

ESTADOS_PERMITIDOS = [
    "Confirmación de servicio",
    "Orden de Servicio Cerrada por el Cliente",
    "Solicitud en Aprobación",
    "Carga de documentos",
    "Validación de documentos",
    "Orden de Servicio Finalizada",
    "Orden de Servicio en Proceso"
]

# =====================================
# ESTILOS
# =====================================

st.markdown("""
<style>
/* Ocultar controles de alojamiento cuando estén dentro del DOM de la app */
[data-testid="stAppViewerBadge"],
[data-testid="stAppViewerBadgeContainer"],
[class*="viewerBadge_container"],
[class*="viewerBadge_link"],
iframe[title="Manage app"],
iframe[title="Administrar aplicación"] {
    display: none !important;
    visibility: hidden !important;
}

@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #213769;
    --casanova: #004876;
    --amarillo: #FFB700;
    --ink: #17233D;
    --muted: #5B6B82;
    --line: #D2DCEB;
    --bg: #F4F7FB;
}

/* ---------- BASE ---------- */
.stApp, [data-testid="stMain"] {
    font-family: "Montserrat", "Century Gothic", Arial, sans-serif;
    background: linear-gradient(180deg, #E6EEF9 0%, #F4F7FB 360px) !important;
    color: var(--ink);
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stSidebar"] { background-color: #F4F7FB; }
[data-testid="stToolbar"], #MainMenu, [data-testid="stDecoration"], footer, [data-testid="stSidebarCollapsedControl"] { display: none !important; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1400px; }

h1, h2, h3, h4, label {
    font-family: "Montserrat", "Century Gothic", Arial, sans-serif;
    color: var(--navy) !important;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p,
[data-testid="stWidgetLabel"] p,
[data-testid="stMarkdownContainer"] p, [data-testid="stRadio"] label,
[data-baseweb="select"] *, [data-baseweb="input"] input,
[data-baseweb="textarea"] textarea, [data-testid="stDateInput"] input {
    color: var(--ink) !important;
}
[data-testid="stCaptionContainer"] p { color: var(--muted) !important; font-weight: 600; }
[data-testid="stWidgetLabel"] p { font-weight: 700; color: var(--navy) !important; }
[data-baseweb="input"] input::placeholder, textarea::placeholder { color: #667589 !important; opacity: 1; }
hr { border-color: #D6E0EE !important; }

/* ---------- ENCABEZADO ---------- */
.st-key-hero {
    position: relative; overflow: hidden;
    background: linear-gradient(120deg, var(--navy) 0%, var(--casanova) 100%);
    border-radius: 20px; padding: 18px 28px;
    border-bottom: 4px solid var(--amarillo);
    box-shadow: 0 12px 30px rgba(33,55,105,.22);
}
.st-key-hero::before {
    content: ""; position: absolute; right: -70px; top: -90px; width: 280px; height: 280px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,183,0,.30), transparent 70%); pointer-events: none;
}
.st-key-hero [data-testid="stImage"] img {
    filter: drop-shadow(0 4px 10px rgba(0,0,0,.35));
}
.hero-kicker { color: rgba(255,255,255,.85) !important; font-size: 13px; font-weight: 700; letter-spacing: 3px; }
.hero-title { color: #FFFFFF !important; font-size: 28px; font-weight: 800; line-height: 1.15; margin-top: 6px; letter-spacing: .3px; }
.hero-title span { color: var(--amarillo) !important; }

.user-chip {
    display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; border-radius: 999px;
    background: white; border: 1.5px solid var(--line); color: var(--navy) !important;
    font-size: 14px; font-weight: 600; box-shadow: 0 2px 8px rgba(33,55,105,.06);
}
.user-chip b { color: var(--navy) !important; font-weight: 800; }
.user-dot { width: 10px; height: 10px; border-radius: 50%; background: #1FA855; display: inline-block; }

/* ---------- TÍTULOS ---------- */
[data-testid="stMain"] [data-testid="stHeading"] h3,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h3 {
    color: var(--navy) !important; font-weight: 800;
    padding-left: 12px; border-left: 5px solid var(--amarillo); line-height: 1.25;
}

/* ---------- MÉTRICAS ---------- */
div[data-testid="stMetric"] {
    background: white; border: 1px solid var(--line); border-top: 4px solid var(--amarillo) !important;
    padding: 12px 16px; border-radius: 14px; box-shadow: 0 3px 12px rgba(33,55,105,.07);
    transition: all .2s ease;
}
div[data-testid="stMetric"]:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(33,55,105,.14); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
    color: var(--muted) !important; font-size: 12px !important; font-weight: 800 !important;
    letter-spacing: .8px; text-transform: uppercase;
}
[data-testid="stMetricValue"] { color: var(--navy) !important; font-weight: 800; font-size: 28px !important; }
[data-testid="stMetricValue"] > div { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; line-height: 1.2; overflow-wrap: anywhere; }

/* ---------- BOTONES ---------- */
div.stButton > button, div.stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
    background-color: var(--navy) !important; color: white !important;
    border: 2px solid var(--navy); border-radius: 12px; min-height: 44px;
    font-weight: 700; transition: all .2s ease; white-space: normal;
}
.stButton button p { font-size: 15px !important; font-weight: 700 !important; }
div.stButton > button:hover, div.stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    background-color: var(--casanova) !important; border-color: var(--amarillo) !important;
    transform: translateY(-1px); box-shadow: 0 6px 14px rgba(33,55,105,.2);
}
.stButton button[kind="primary"] { background: var(--amarillo) !important; color: var(--navy) !important; border-color: var(--amarillo) !important; }
.stButton button[kind="primary"]:hover { background: #FFC933 !important; border-color: var(--navy) !important; }
[data-testid="stButton"] button p, [data-testid="stDownloadButton"] button p, [data-testid="stFormSubmitButton"] button p { color: white !important; }
[data-testid="stButton"] button[kind="primary"] p { color: var(--navy) !important; }
.stButton button:disabled { opacity: .5; }

/* ---------- MENÚ Y RADIOS (PÍLDORAS) ---------- */
[data-testid="stRadio"] [role="radiogroup"] { gap: 6px; }
[data-testid="stRadio"] label[data-baseweb="radio"] {
    background: white; border: 1.5px solid var(--line); border-radius: 999px;
    padding: 6px 16px; margin-right: 2px; transition: all .15s ease;
}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child { display: none; }
[data-testid="stRadio"] label[data-baseweb="radio"] p { color: var(--ink) !important; font-weight: 700; }
[data-testid="stRadio"] label[data-baseweb="radio"]:hover { border-color: var(--casanova); background: #EEF3FA; }
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
    background: var(--navy); border-color: var(--amarillo); box-shadow: 0 3px 10px rgba(33,55,105,.22);
}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p { color: white !important; }
.st-key-modulo [role="radiogroup"] {
    background: white; border: 1px solid var(--line); border-radius: 16px; padding: 8px 10px;
    box-shadow: 0 3px 12px rgba(33,55,105,.07);
}

/* ---------- INPUTS ---------- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
    background: white !important; border-radius: 10px !important; border: 1.5px solid var(--line) !important;
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea { background: white !important; font-weight: 600; }
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within {
    border-color: var(--casanova) !important; box-shadow: 0 0 0 3px rgba(0,72,118,.12) !important;
}
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li { background: white !important; color: var(--ink) !important; font-weight: 600 !important; }
div[data-baseweb="popover"] li:hover { background: #EEF3FA !important; }

/* ---------- FORMULARIOS, TABLAS, EXPANDERS, TABS ---------- */
[data-testid="stForm"] {
    background: white; border: 1px solid var(--line); border-radius: 16px; padding: 20px;
    box-shadow: 0 4px 14px rgba(33,55,105,.07);
}
.st-key-login { max-width: 520px; margin: 0 auto; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(33,55,105,.06); }
[data-testid="stExpander"] { background: white; border: 1px solid var(--line) !important; border-radius: 14px; box-shadow: 0 2px 8px rgba(33,55,105,.05); }
[data-testid="stExpander"] summary p { color: var(--navy) !important; font-weight: 800; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stPlotlyChart"] {
    background: white; border: 1px solid var(--line); border-radius: 14px; padding: 6px;
    box-shadow: 0 2px 10px rgba(33,55,105,.06);
}
.stTabs [data-baseweb="tab"] p { color: var(--navy) !important; font-weight: 800; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--amarillo) !important; height: 4px; }
[data-testid="stProgress"] [role="progressbar"] > div > div, [data-testid="stProgress"] div[data-baseweb="progress-bar"] > div > div { background-color: var(--amarillo) !important; }

@keyframes aparecer { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
div[data-testid="stMetric"], [data-testid="stForm"], .user-chip { animation: aparecer .35s ease both; }

@media (max-width: 768px) {
    .block-container { padding: 1rem; }
    .hero-title { font-size: 20px; }
    [data-testid="stMetricValue"] { font-size: 22px !important; }
}
</style>
""", unsafe_allow_html=True)

# =====================================
# SUPABASE
# =====================================

try:
    if "supabase" not in st.session_state:
        st.session_state.supabase = create_client(
            st.secrets["SUPABASE_URL"],
            st.secrets["SUPABASE_KEY"]
        )

    db = st.session_state.supabase

except Exception:
    st.error("No fue posible configurar Supabase. Revisa Secrets.")
    st.stop()

# =====================================
# FUNCIONES
# =====================================

def cliente_privado():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_SERVICE_KEY"])


def administrador_privado():
    identidad = db.auth.get_user().user
    if not identidad or identidad.id != st.session_state.get("usuario_id"):
        raise PermissionError("Sesión inválida")
    privado = cliente_privado()
    filas = privado.table("perfiles").select("rol,activo").eq("id", identidad.id).execute().data
    if not filas or not filas[0]["activo"] or filas[0]["rol"] != "maestro":
        raise PermissionError("Acceso denegado")
    return privado


def normalizar_serie(valor):
    if pd.isna(valor):
        return ""
    return re.sub(r"[^A-Z0-9]", "", str(valor).upper())


def normalizar_texto(valor):
    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )
    return " ".join(texto.split())


def interpretar_fecha(valor):
    if pd.isna(valor) or not str(valor).strip():
        return None
    texto = str(valor).strip()
    # Excel puede entregar fechas como objetos o texto ISO.
    if re.match(r"^\d{4}-\d{2}-\d{2}", texto):
        fecha = pd.to_datetime(texto, errors="coerce", yearfirst=True)
    else:
        fecha = pd.to_datetime(texto, errors="coerce", dayfirst=True)
    if pd.isna(fecha):
        return None
    if fecha.tzinfo is not None:
        fecha = fecha.tz_convert("America/Mexico_City").tz_localize(None)
    return fecha.isoformat()


def mostrar(valor):
    if pd.isna(valor):
        return "Sin información"

    if isinstance(valor, (date, datetime)):
        return valor.strftime("%d/%m/%Y")

    texto = str(valor).strip()

    if texto.lower() in ("", "nan", "none"):
        return "Sin información"

    return texto


def consultar_tabla(tabla):
    registros = []
    inicio = 0
    limite = 500

    while True:
        respuesta = (
            db.table(tabla)
            .select("*")
            .order("id")
            .range(inicio, inicio + limite - 1)
            .execute()
        )

        bloque = respuesta.data or []
        registros.extend(bloque)

        if len(bloque) < limite:
            break

        inicio += limite

    return registros


def consultar_por_revisiones(tabla, ids):
    registros = []
    ids = [int(i) for i in ids]
    for pos in range(0, len(ids), 100):
        lote = ids[pos:pos+100]
        inicio = 0
        while True:
            bloque = db.table(tabla).select("*").in_("revision_id", lote).order("id").range(inicio, inicio+499).execute().data or []
            registros.extend(bloque)
            if len(bloque) < 500:
                break
            inicio += 500
    return registros


def descargar_base_maestra():

    respuesta = requests.get(API_URL, timeout=90)
    respuesta.raise_for_status()

    archivo = BytesIO(respuesta.content)

    try:
        df = pd.read_excel(archivo, usecols=lambda c: str(c).strip() in COLUMNAS or normalizar_texto(c) in {"marca", "estatus", "subestatus"})
    except Exception:
        archivo.seek(0)
        df = pd.read_csv(archivo, usecols=lambda c: str(c).strip() in COLUMNAS or normalizar_texto(c) in {"marca", "estatus", "subestatus"})

    df.columns = df.columns.astype(str).str.strip()

    faltantes = [
        c for c in COLUMNAS
        if c not in df.columns
    ]

    if faltantes:
        raise ValueError(
            "Columnas faltantes: " + ", ".join(faltantes)
        )

    for campo in ["Marca", "Estatus", "Subestatus"]:
        coincidencia = next((c for c in df.columns if normalizar_texto(c) == normalizar_texto(campo)), None)
        df[campo] = df[coincidencia] if coincidencia else "Sin información"
    df = df[COLUMNAS + ["Marca", "Estatus", "Subestatus"]].copy()

    df["Serie"] = df["Serie"].apply(normalizar_serie)

    df["Nombre Cliente"] = (
        df["Nombre Cliente"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    df.loc[
        df["Nombre Cliente"].str.upper().isin([
            "",
            "SIN INFORMACION",
            "SIN INFORMACIÓN",
            "NAN",
            "NONE"
        ]),
        "Nombre Cliente"
    ] = "SIN CONTRATO"

    df["_placa_normalizada"] = df["Placa"].apply(normalizar_serie)
    df.attrs["actualizada"] = datetime.now().astimezone().isoformat()
    registrar_memoria("base maestra cargada")
    return df


@st.cache_resource(show_spinner=False, max_entries=1)
def estado_base_maestra():
    from threading import RLock
    return {"lock": RLock(), "df": None}


def cargar_base(actualizar=False):
    estado = estado_base_maestra()
    with estado["lock"]:
        if estado["df"] is None or actualizar:
            with st.spinner("Descargando base maestra..."):
                nueva = descargar_base_maestra()
            estado["df"] = nueva
        return estado["df"]


def folios_serie(serie):
    filas = []
    for inicio in range(0, 1000000, 500):
        bloque = db.table("atenciones_vehiculo").select("*").eq("serie", serie).order("id").range(inicio, inicio+499).execute().data or []
        filas.extend(bloque)
        if len(bloque) < 500:
            break
    return filas


def fecha_asig(valor):
    if valor is None or pd.isna(valor) or valor == "":
        return "Sin registro"
    f = pd.Timestamp(valor)
    if f.tzinfo is not None:
        f = f.tz_convert("America/Mexico_City")
    return f.strftime("%d/%m/%Y %H:%M")


def dias_asig(f):
    inicio = f.get("fecha_creacion") or f.get("fecha_registro")
    fin = f.get("fecha_conclusion") if f.get("situacion") == "Concluido" else pd.Timestamp.now(tz="America/Mexico_City")
    if not inicio or fin is None:
        return None
    def local(v):
        t = pd.Timestamp(v)
        return t.tz_convert("America/Mexico_City") if t.tzinfo else t.tz_localize("America/Mexico_City")
    return max(0, (local(fin).date()-local(inicio).date()).days)


def tabla_asig(filas, nombres):
    return pd.DataFrame([{"Folio": f["folio"], "Situación": f.get("situacion"),
        "Trámites": ", ".join(f.get("tramites") or []), "Conceptos Excel": f.get("conceptos"),
        "Fecha de creación": fecha_asig(f.get("fecha_creacion") or (f.get("fecha_registro") if f.get("origen")=="Manual" else None)), "Días abiertos": dias_asig(f), "Origen": f.get("origen"), "Registrado por": nombres.get(f.get("registrado_por"), "Sin registro / no visible"),
        "Registro": fecha_asig(f.get("fecha_registro")), "Conclusión": fecha_asig(f.get("fecha_conclusion")),
        "Concluido por": nombres.get(f.get("concluido_por"), "Sin registro / no visible"),
        "Estado Excel": f.get("estado_atencion"), "Observaciones": f.get("observaciones")} for f in filas]).fillna("—").replace("", "—")


def panel_asig(serie, editable, prefijo):
    filas = folios_serie(serie)
    nombres = {p["id"]: p["nombre"] for p in db.rpc("responsables_asig", {"p_serie": serie}).execute().data}
    a,b = st.columns(2)
    a.metric("ASIG abiertos", sum(f.get("situacion")=="Abierto" for f in filas))
    b.metric("ASIG concluidos", sum(f.get("situacion")=="Concluido" for f in filas))
    if filas:
        mostrar_tabla(f"ASIG_{prefijo}_{serie}.xlsx", tabla_asig(filas,nombres), hide_index=True, use_container_width=True)
    if not editable:
        return
    reqs = db.table("checklist_requisitos").select("requisito").eq("activo",True).order("orden").execute().data or []
    opciones = list(dict.fromkeys(r["requisito"] for r in reqs))
    with st.expander("+ Agregar ASIG"):
        alta_key = prefijo+"_alta_"+serie
        with st.form(alta_key+str(st.session_state.get(alta_key+"_version", 0))):
            folio = st.text_input("Folio ASIG").strip().upper()
            tramites = st.multiselect("Trámites solicitados", opciones)
            otro = st.text_input("Otro trámite (opcional)").strip()
            situacion = st.radio("Situación", ["Abierto","Concluido"], horizontal=True)
            obs = st.text_area("Observaciones (opcional)")
            guardar = st.form_submit_button("Guardar ASIG")
        if guardar:
            if not re.fullmatch(r"ASIG[A-Z0-9]+",folio) or not (tramites or otro):
                st.warning("Indica un folio ASIG válido y al menos un trámite.")
            elif any(f["folio"]==folio for f in filas):
                st.warning("El folio ya existe para esta unidad. Utiliza la opción de seguimiento.")
            else:
                db.table("atenciones_vehiculo").insert({"serie":serie,"folio":folio,"origen":"Manual","fecha_creacion":pd.Timestamp.now(tz="America/Mexico_City").tz_localize(None).isoformat(),"estado_atencion":"Registro manual","situacion":situacion,"tramites":tramites+([otro] if otro else []),"observaciones":obs}).execute()
                st.session_state[alta_key+"_version"] = st.session_state.get(alta_key+"_version", 0)+1
                st.rerun()
    if filas:
        with st.expander("Seguimiento e historial ASIG"):
            elegido = st.selectbox("Folio", filas, format_func=lambda f: f["folio"], key=prefijo+"_folio_"+serie)
            with st.form(prefijo+"_seguimiento_"+serie+str(elegido["id"])):
                actuales = elegido.get("tramites") or []
                adicionales = st.multiselect("Agregar trámites", [x for x in opciones if x not in actuales])
                otro = st.text_input("Otro trámite adicional").strip()
                situacion = st.radio("Situación", ["Abierto","Concluido"], index=int(elegido.get("situacion")=="Concluido"), horizontal=True)
                guardar = st.form_submit_button("Guardar seguimiento")
            if guardar:
                db.table("atenciones_vehiculo").update({"situacion":situacion,"tramites":list(dict.fromkeys(actuales+adicionales+([otro] if otro else [])))}).eq("id",elegido["id"]).execute()
                st.rerun()
            eventos = []
            for inicio in range(0, 100000000, 500):
                bloque = db.table("historial_asig").select("folio,movimiento,nombre_usuario,fecha_movimiento").eq("asig_id",elegido["id"]).order("id",desc=True).range(inicio, inicio + 499).execute().data or []
                eventos.extend(bloque)
                if len(bloque) < 500:
                    break
            if eventos:
                mostrar_tabla(f"Historial_ASIG_{prefijo}_{serie}.xlsx", pd.DataFrame(eventos).assign(movimiento=lambda d: d.apply(lambda r: str(r["movimiento"]).replace("ASIG", r["folio"], 1) if str(r["movimiento"]).startswith("ASIG") else r["folio"]+" · "+r["movimiento"], axis=1)).drop(columns=["folio"]).assign(fecha_movimiento=lambda d: d["fecha_movimiento"].map(fecha_asig)).rename(columns={"movimiento":"Movimiento","nombre_usuario":"Responsable","fecha_movimiento":"Fecha y hora"}).fillna("—"),hide_index=True,use_container_width=True)






def permite_no_aplica(requisito):
    nombre = normalizar_texto(requisito)
    return nombre in {"permiso antra estampa", "permiso antra documento", "permisos antra", "permiso antra"}



def asegurar_requisitos_checklist():
    """
    Aplica únicamente los ajustes solicitados a checklist_requisitos.
    Las actualizaciones se realizan por nombre y son idempotentes:
    no se duplican los requisitos al volver a cargar el checklist.
    """
    privado = cliente_privado()
    tabla = privado.table("checklist_requisitos")
    existentes = tabla.select("*").execute().data or []

    def buscar_nombres(*nombres):
        buscados = {normalizar_texto(n) for n in nombres}
        return [
            r for r in existentes
            if normalizar_texto(r.get("requisito", "")) in buscados
        ]

    def actualizar_nombre(nombre_anterior, nombre_nuevo):
        coincidencias = buscar_nombres(nombre_anterior, nombre_nuevo)
        actuales = [
            r for r in coincidencias
            if normalizar_texto(r.get("requisito", "")) == normalizar_texto(nombre_nuevo)
        ]
        anteriores = [
            r for r in coincidencias
            if normalizar_texto(r.get("requisito", "")) == normalizar_texto(nombre_anterior)
        ]

        if actuales:
            principal = actuales[0]
            # Si ya existe el nombre nuevo, desactiva cualquier fila antigua
            # equivalente para evitar mostrar dos veces la misma pregunta.
            for duplicado in anteriores:
                tabla.update({"activo": False}).eq("id", duplicado["id"]).execute()
            return principal

        if anteriores:
            principal = anteriores[0]
            tabla.update({"requisito": nombre_nuevo}).eq("id", principal["id"]).execute()
            principal["requisito"] = nombre_nuevo
            return principal

        return None

    # 1. Renombrar PRESENCIA TC.
    tarjeta = actualizar_nombre(
        "PRESENCIA TC",
        "PRESENTA TARJETA DE CIRCULACIÓN"
    )
    if tarjeta is None:
        raise ValueError(
            "No se encontró PRESENCIA TC en checklist_requisitos; "
            "no fue posible renombrarlo."
        )

    # 2. Mantener el engomado en la categoría de PLACA TRASERA.
    engomado = actualizar_nombre("PRESENTA ENGOMADO", "PRESENTA ENGOMADO DE PLACA")
    traseras = buscar_nombres("PLACA TRASERA")
    if not traseras:
        raise ValueError("No se encontró PLACA TRASERA.")
    trasera = traseras[0]
    if engomado is None:
        tabla.insert({
            "categoria": trasera["categoria"],
            "requisito": "PRESENTA ENGOMADO DE PLACA",
            "requiere_fecha": False,
            "nombre_campo_fecha": None,
            "activo": True,
            "orden": int(trasera.get("orden") or 0) + 1
        }).execute()

    # 3. La fecha de vencimiento ANTRA corresponde solamente a
    # PERMISO ANTRA DOCUMENTO.
    antra_documento = next(
        (
            r for r in existentes
            if normalizar_texto(r.get("requisito", "")) == "permiso antra documento"
        ),
        None
    )
    if antra_documento is None:
        raise ValueError(
            "No se encontró PERMISO ANTRA DOCUMENTO en checklist_requisitos; "
            "no fue posible configurar FECHA VENCIMIENTO ANTRA."
        )

    if not antra_documento.get("requiere_fecha") or antra_documento.get("nombre_campo_fecha") != "FECHA VENCIMIENTO ANTRA":
        tabla.update({
            "requiere_fecha": True,
            "nombre_campo_fecha": "FECHA VENCIMIENTO ANTRA"
        }).eq("id", antra_documento["id"]).execute()

    # 4. Mantener REPUVE en la categoría de la tarjeta de circulación.
    if not buscar_nombres("PRESENTA HOLOGRAMA REPUVE"):
        tabla.insert({
            "categoria": tarjeta["categoria"],
            "requisito": "PRESENTA HOLOGRAMA REPUVE",
            "requiere_fecha": False,
            "nombre_campo_fecha": None,
            "activo": True,
            "orden": int(tarjeta.get("orden") or 0)
        }).execute()

    # Reubicar las filas existentes sin cambiar sus identificadores.
    filas = tabla.select("*").order("orden").execute().data or []
    def localizar(nombre):
        return next((r for r in filas if r.get("activo") and
                     normalizar_texto(r.get("requisito", "")) == normalizar_texto(nombre)), None)

    engomado = localizar("PRESENTA ENGOMADO DE PLACA")
    repuve = localizar("PRESENTA HOLOGRAMA REPUVE")
    trasera = localizar("PLACA TRASERA")
    tarjeta = localizar("PRESENTA TARJETA DE CIRCULACIÓN")
    if all(r is not None for r in (engomado, repuve, trasera, tarjeta)):
        ordenadas = [r for r in filas if r["id"] not in {engomado["id"], repuve["id"]}]
        ordenadas.insert(ordenadas.index(trasera) + 1, engomado)
        ordenadas.remove(tarjeta)
        ordenadas[0:0] = [repuve, tarjeta]
        categorias = {engomado["id"]: trasera["categoria"], repuve["id"]: tarjeta["categoria"]}
        # Reutilizar el orden existente si ya es estrictamente creciente.
        numeros = [int(r.get("orden") or 0) for r in ordenadas]
        if any(a >= b for a, b in zip(numeros, numeros[1:])):
            numeros = list(range(1, len(ordenadas) + 1))
        for r, numero in zip(ordenadas, numeros):
            cambios = {}
            if r.get("orden") != numero:
                cambios["orden"] = numero
            categoria = categorias.get(r["id"], r["categoria"])
            if r["categoria"] != categoria:
                cambios["categoria"] = categoria
            if cambios:
                tabla.update(cambios).eq("id", r["id"]).execute()


def estado_respuesta(r):
    if r is None:
        return "SIN REGISTRO"
    if r.get("no_aplica"):
        return "NO APLICA"
    if r.get("respuesta") is True:
        return "SÍ"
    if r.get("respuesta") is False:
        return "NO"
    return "SIN REVISAR"


def construir_concentrado(df, respuestas, requisitos):
    columnas = {
        "id": "ID revisión", "serie": "Serie", "placa": "Placa",
        "linea": "Línea", "modelo": "Modelo", "unidad_negocio": "Unidad de negocio",
        "nombre_cliente": "Nombre cliente", "almacen": "Almacén",
        "usuario": "Usuario", "Sucursal": "Sucursal",
        "Fecha de revisión": "Fecha de revisión", "estatus": "Estatus",
        "observaciones": "Observaciones"
    }
    base = df[list(columnas)].copy().rename(columns=columnas)
    detalle = {(r["revision_id"], r["requisito_id"]): r for r in respuestas}
    usados = {r["requisito_id"] for r in respuestas}
    for req in sorted(requisitos, key=lambda r: (r.get("orden") or 0, r["id"])):
        if not req.get("activo") and req["id"] not in usados:
            continue
        nombre = req["requisito"].upper()
        if nombre in base.columns:
            nombre += f" ({req['id']})"
        filas = [detalle.get((i, req["id"])) for i in base["ID revisión"]]
        base[nombre] = [estado_respuesta(r) for r in filas]
        if req.get("requiere_fecha") or any(r and r.get("fecha_vencimiento") for r in filas):
            campo = (req.get("nombre_campo_fecha") or f"FECHA {nombre}").upper()
            if campo in base.columns:
                campo += f" ({req['id']})"
            base[campo] = pd.to_datetime([r.get("fecha_vencimiento") if r else None for r in filas], errors="coerce")
    return base


def tabla_visible(df):
    vista = df.copy()
    for col in vista.columns:
        if pd.api.types.is_datetime64_any_dtype(vista[col]):
            formato = "%d/%m/%Y %H:%M" if col == "Fecha de revisión" else "%d/%m/%Y"
            vista[col] = vista[col].dt.strftime(formato)
        vista[col] = vista[col].astype(object).where(vista[col].notna(), "—").replace("", "—")
    return vista


def config_tabla(df):
    config = {col: st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm" if col == "Fecha de revisión" else "DD/MM/YYYY") for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])}
    for col in ("Serie", "Placa"):
        if col in df.columns:
            config[col] = st.column_config.TextColumn(pinned=True, width="medium")
    for col in df.columns:
        if col not in config and len(col) > 22:
            config[col] = st.column_config.Column(width="large")
    return config


def excel_concentrado(df):
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    salida = BytesIO()
    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Concentrado", index=False)
        ws = writer.sheets["Concentrado"]
        ws.freeze_panes = "D2"
        ws.auto_filter.ref = ws.dimensions
        ws.row_dimensions[1].height = 32
        for j, col in enumerate(df.columns, 1):
            celda = ws.cell(1, j)
            celda.fill = PatternFill("solid", fgColor="213769")
            celda.font = Font(bold=True, color="FFFFFF")
            celda.alignment = Alignment(wrap_text=True, vertical="center")
            ancho = max([len(str(col))] + [len(str(v)) for v in df[col].dropna().head(1000)])
            ws.column_dimensions[get_column_letter(j)].width = min(45, max(14, ancho + 3))
            for fila in range(2, ws.max_row + 1):
                c = ws.cell(fila, j)
                if isinstance(c.value, datetime):
                    c.number_format = "dd/mm/yyyy hh:mm" if col == "Fecha de revisión" else "dd/mm/yyyy"
                elif isinstance(c.value, str):
                    c.data_type = "s"
                    colores = {"SÍ": ("EEF2F8", "004876"), "NO": ("FFB700", "213769"), "SIN REVISAR": ("EEF2F8", "213769"), "NO APLICA": ("EEF2F8", "213769"), "SIN REGISTRO": ("EEF2F8", "213769")}
                    if c.value in colores:
                        fondo, letra = colores[c.value]
                        c.fill = PatternFill("solid", fgColor=fondo)
                        c.font = Font(color=letra)
    return salida.getvalue()


def descargar_excel(tablas, nombre, etiqueta="📥 Descargar Excel"):
    # Generación diferida: Streamlit ejecuta esta función al descargar.
    def generar():
        from openpyxl import Workbook
        from openpyxl.cell import WriteOnlyCell
        from openpyxl.utils import get_column_letter
        salida = BytesIO()
        wb = Workbook(write_only=True)
        for hoja, datos in tablas.items():
            ws = wb.create_sheet(hoja[:31])
            ws.freeze_panes = "A2"
            if len(datos.columns):
                ws.auto_filter.ref = f"A1:{get_column_letter(len(datos.columns))}{len(datos)+1}"
            def celda(v):
                if pd.isna(v):
                    v = None
                elif hasattr(v, "item") and not isinstance(v, (str, datetime, date)):
                    v = v.item()
                c = WriteOnlyCell(ws, value=v)
                if isinstance(v, str):
                    c.data_type = "s"
                return c
            ws.append([celda(str(c)) for c in datos.columns])
            for fila in datos.itertuples(index=False, name=None):
                ws.append([celda(v) for v in fila])
        wb.save(salida)
        registrar_memoria("Excel generado")
        return salida.getvalue()
    st.download_button(etiqueta, generar, nombre,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="export_" + nombre, on_click="ignore")


def mostrar_tabla(nombre, datos, **opciones):
    tabla = datos if isinstance(datos, pd.DataFrame) else pd.DataFrame(datos)
    st.dataframe(tabla, **opciones)
    descargar_excel({"Datos": tabla}, nombre, "📥 Exportar a Excel")


# =====================================
# ENCABEZADO
# =====================================

with st.container(key="hero"):
    logo_col, titulo_col = st.columns([2, 5], vertical_alignment="center")
    with logo_col:
        try:
            st.image(str(LOGO_CASANOVA), width=260)
        except Exception:
            st.markdown(
                '<div class="hero-title" style="font-size:34px;letter-spacing:3px">CASANO<span>VA</span></div>',
                unsafe_allow_html=True
            )
    with titulo_col:
        st.markdown(
            '<div class="hero-kicker">CONTROL DE TRÁMITES VEHICULARES</div>'
            '<div class="hero-title">LISTA DE VERIFICACIÓN DE <span>CASANOVA</span></div>',
            unsafe_allow_html=True
        )

st.divider()

# =====================================
# INICIO DE SESIÓN
# =====================================

if "usuario_id" not in st.session_state:

    st.subheader("🔐 Iniciar sesión")

    with st.form("login"):

        correo = st.text_input("Usuario o correo electrónico")

        password = st.text_input(
            "Contraseña",
            type="password"
        )

        entrar = st.form_submit_button(
            "Iniciar sesión"
        )

    if entrar:

        try:
            identificador = correo.strip().lower()
            if "@" not in identificador:
                privado = cliente_privado()
                filas = privado.table("perfiles").select("id,activo").eq("usuario", identificador).execute().data
                if not filas or not filas[0]["activo"]:
                    raise ValueError("Acceso inválido")
                identificador = privado.auth.admin.get_user_by_id(filas[0]["id"]).user.email
            resultado = db.auth.sign_in_with_password({
                "email": identificador,
                "password": password
            })

            st.session_state.usuario_id = (
                resultado.user.id
            )

            st.rerun()

        except Exception:
            st.error("Usuario o contraseña incorrectos.")

    st.stop()

# =====================================
# PERFIL Y PERMISOS
# =====================================

try:

    perfiles = (
        db.table("perfiles")
        .select("*")
        .eq("id", st.session_state.usuario_id)
        .execute()
        .data
    )

    if not perfiles or not perfiles[0]["activo"]:
        st.error("Tu usuario no tiene acceso activo.")

        if st.button("Volver al inicio"):
            st.session_state.clear()
            st.rerun()

        st.stop()

    perfil = perfiles[0]

except Exception:
    st.error("No fue posible consultar tu perfil.")

    if st.button("Iniciar sesión nuevamente"):
        st.session_state.clear()
        st.rerun()

    st.stop()

rol_actual = perfil["rol"]
es_maestro = rol_actual == "maestro"
es_admin = rol_actual in ("maestro", "administrador")
consulta_general = es_admin or rol_actual == "administracion_flota"
puede_capturar = es_admin or rol_actual == "capturista"
ROLES = ["capturista", "administrador", "administracion_flota", "maestro"]
ETIQUETAS = {"capturista": "Capturista", "administrador": "Administrador operativo", "administracion_flota": "Administración de Flota", "maestro": "Maestro"}

usuario_id = perfil["id"]
nombre_usuario = perfil["nombre"]

# =====================================
# SUCURSALES
# =====================================

try:

    sucursales = (
        db.table("sucursales")
        .select("*")
        .eq("activa", True)
        .execute()
        .data
    )

except Exception:
    st.error("No fue posible consultar las sucursales.")
    st.stop()

mapa_sucursales = {
    s["id"]: s["nombre"]
    for s in sucursales
}

# =====================================
# MENÚ
# =====================================

opciones = (["Capturar checklist"] if puede_capturar else []) + ["Historial", "Dashboard", "Mi contraseña"]
if consulta_general:
    opciones.extend(["Gestión ASIG", "Carga de ASIG"])
if es_maestro:
    opciones.append("Administración")
if st.session_state.get("modulo") not in opciones:
    st.session_state["modulo"] = opciones[0]
a, b, c = st.columns([5, 3, 1], vertical_alignment="center")
a.caption("Control documental vehicular")
b.markdown(
    f'<div class="user-chip"><span class="user-dot"></span>'
    f'<b>{html.escape(str(nombre_usuario))}</b> · {html.escape(str(ETIQUETAS.get(rol_actual, rol_actual)))}</div>',
    unsafe_allow_html=True
)
if c.button("Cerrar sesión"):
    try:
        db.auth.sign_out()
    finally:
        st.session_state.clear()
    st.rerun()
modulo = st.radio("Menú principal", opciones, horizontal=True, key="modulo", label_visibility="collapsed")
if consulta_general and st.button("Actualizar base maestra"):
    try:
        cargar_base(actualizar=True)
        st.success("Base actualizada")
    except Exception:
        st.error("No se pudo actualizar la base. Se conserva la última copia disponible, si existe.")

# =====================================
# CAPTURA DE CHECKLIST
# =====================================

if modulo == "Capturar checklist" and puede_capturar:

    st.subheader("🔎 Consulta de vehículos")

    def nueva_revision():
        st.session_state.pop("guardado_ok", None)
        st.session_state.pop("serie_para_abrir", None)
        st.session_state["busqueda_serie"] = ""
        st.session_state["captura_version"] = st.session_state.get("captura_version", 0) + 1
        st.session_state["subir_inicio"] = True

    if st.session_state.pop("subir_inicio", False):
        components.html(
            "<!-- " + uuid.uuid4().hex + " --><script>try{const d=window.parent.document;"
            "const m=d.querySelector('[data-testid=stMain]')||d.querySelector('section.main');"
            "if(m)m.scrollTo({top:0,behavior:'smooth'});window.parent.scrollTo(0,0);}catch(e){}</script>",
            height=0
        )
    mensaje_guardado = st.session_state.get("guardado_ok")
    if mensaje_guardado:
        st.success(mensaje_guardado)
        st.button("Nueva revisión", type="primary", on_click=nueva_revision, key="nueva_revision_ok")
        st.stop()

    if not mapa_sucursales:
        st.warning("No tienes una sucursal asignada.")
        st.stop()

    borradores_disponibles = []
    try:
        borradores_disponibles = db.table("checklist_borradores").select("serie,sucursal_id,actualizado").eq("usuario_id", usuario_id).order("actualizado", desc=True).execute().data or []
        borradores_disponibles = [b for b in borradores_disponibles if b["sucursal_id"] in mapa_sucursales]
    except Exception:
        st.warning("La recuperación de borradores no está disponible. Verifica la instalación SQL.")
    if borradores_disponibles:
        elegido_borrador = st.selectbox("Borradores pendientes", range(len(borradores_disponibles)), format_func=lambda i: borradores_disponibles[i]["serie"] + " · " + mapa_sucursales[borradores_disponibles[i]["sucursal_id"]])
        def recuperar_borrador():
            b = borradores_disponibles[elegido_borrador]
            st.session_state["sucursal_captura"] = b["sucursal_id"]
            st.session_state["busqueda_serie"] = b["serie"]
            st.session_state["captura_version"] = st.session_state.get("captura_version", 0) + 1
        st.button("Recuperar borrador", on_click=recuperar_borrador)
    if st.session_state.get("sucursal_captura") not in mapa_sucursales:
        st.session_state.pop("sucursal_captura", None)
    sucursal_id = st.selectbox(
        "Sucursal de captura",
        list(mapa_sucursales.keys()), key="sucursal_captura",
        format_func=lambda x: mapa_sucursales[x]
    )


    try:
        df = cargar_base()

        st.caption(f"Base conectada | {len(df):,} vehículos | Actualizada: {pd.Timestamp(df.attrs['actualizada']).tz_convert('America/Mexico_City').strftime('%d/%m/%Y %H:%M')}")

    except Exception:
        st.error("No fue posible consultar la API maestra.")
        st.stop()

    busqueda = st.text_input(
        "Serie completa, últimos 9 caracteres o placa",
        key="busqueda_serie", value=st.session_state.pop("serie_para_abrir", "")
    )

    if busqueda:

        busqueda = normalizar_serie(busqueda)

        placas = df["_placa_normalizada"]
        coincidencia_serie = df["Serie"].eq(busqueda)
        if len(busqueda) == 9:
            coincidencia_serie = coincidencia_serie | df["Serie"].str.endswith(busqueda)
        resultados = df[coincidencia_serie | placas.eq(busqueda)] if busqueda else df.iloc[0:0]

        if resultados.empty:
            st.error("No encontramos la unidad.")
            st.stop()

        seleccion = st.selectbox(
            "Vehículo encontrado",
            resultados.index.tolist(),
            key=f"vehiculo_captura_{st.session_state.get('captura_version', 0)}",
            format_func=lambda i: (
                f"{resultados.loc[i, 'Serie']} | "
                f"{resultados.loc[i, 'Linea']} | "
                f"{resultados.loc[i, 'Placa']}"
            )
        )

        unidad = resultados.loc[seleccion]
        serie = unidad["Serie"]

        st.divider()
        st.subheader("📋 Información del vehículo")

        c1, c2, c3 = st.columns(3)

        c1.metric("Marca", mostrar(unidad["Marca"]))
        c2.metric("Línea", mostrar(unidad["Linea"]))
        c3.metric("Modelo", mostrar(unidad["Modelo"]))

        c1, c2, c3 = st.columns(3)

        c1.metric("Placa", mostrar(unidad["Placa"]))

        c2.metric(
            "Unidad de negocio",
            mostrar(unidad["Unidad de Negocio"])
        )

        c3.metric(
            "Cliente",
            mostrar(unidad["Nombre Cliente"])
        )

        st.write("**Serie completa:**", serie)

        st.write(
            "**Estatus:**", mostrar(unidad["Estatus"])
        )

        st.write("**Subestatus:**", mostrar(unidad["Subestatus"]))
        st.write(
            "**Almacén:**",
            mostrar(unidad["Almacen"])
        )

        # =============================
        # FOLIOS ASIG
        # =============================

        st.divider()
        st.subheader("📂 Folios ASIG")
        try:
            panel_asig(serie, consulta_general, "captura")
        except Exception:
            st.warning("No fue posible consultar o guardar los ASIG.")

        # =============================
        # CHECKLIST DINÁMICO
        # =============================

        st.divider()
        st.subheader("📝 Checklist documental")

        try:
            # Aplica los cambios solicitados a los requisitos sin duplicarlos.
            asegurar_requisitos_checklist()

            requisitos = (
                db.table("checklist_requisitos")
                .select("*")
                .eq("activo", True)
                .order("orden")
                .execute()
                .data
            )

        except Exception as error:
            st.error("No fue posible cargar el checklist ni actualizar sus requisitos.")
            st.caption(f"Diagnóstico: {type(error).__name__}: {error}")
            st.stop()

        if not requisitos:
            st.warning("No existen requisitos activos.")
            st.stop()

        ultima = db.table("checklist_revisiones").select("id,fecha_revision,usuario,sucursal_id,estatus").eq("serie", serie).order("fecha_revision", desc=True).order("id", desc=True).limit(1).execute().data
        previas = {}
        if ultima:
            previas = {r["requisito_id"]: r for r in db.table("checklist_respuestas").select("*").eq("revision_id", ultima[0]["id"]).execute().data}
            anterior = ultima[0]
            fecha_anterior = pd.Timestamp(anterior["fecha_revision"]).tz_convert("America/Mexico_City").strftime("%d/%m/%Y %H:%M")
            st.caption(f"Última revisión accesible: {fecha_anterior} · {anterior['usuario']} · {mapa_sucursales.get(anterior['sucursal_id'], 'Sucursal no visible')} · {anterior['estatus']}")
        borrador = {}
        borrador_ok = True
        try:
            filas_b = db.table("checklist_borradores").select("contenido").eq("usuario_id", usuario_id).eq("serie", serie).eq("sucursal_id", sucursal_id).execute().data or []
            borrador = filas_b[0]["contenido"] if filas_b else {}
        except Exception:
            borrador_ok = False
        borrador_respuestas = {r["requisito_id"]: r for r in borrador.get("respuestas", [])}
        respuestas = []
        valores_borrador = []

        with st.container():

            categoria_anterior = None

            for r in requisitos:

                if r["categoria"] != categoria_anterior:

                    st.markdown(
                        f"### {r['categoria'].upper()}"
                    )

                    categoria_anterior = r["categoria"]

                clave = f"{serie}_{sucursal_id}_{r['id']}_{ultima[0]['id'] if ultima else 0}_{st.session_state.get('captura_version', 0)}"
                previa = previas.get(r["id"], {})
                previa = borrador_respuestas.get(r["id"], previa)
                opciones_respuesta = ["Sí", "No"] + (["No aplica"] if permite_no_aplica(r["requisito"]) else [])
                anterior_respuesta = {"SÍ": "Sí", "NO": "No", "NO APLICA": "No aplica"}.get(estado_respuesta(previa))
                indice = opciones_respuesta.index(anterior_respuesta) if anterior_respuesta in opciones_respuesta else None

                respuesta = st.radio(
                    r["requisito"].upper(),
                    opciones_respuesta,
                    index=indice,
                    horizontal=True,
                    key=f"respuesta_{clave}"
                )


                fecha = None

                if normalizar_texto(r["requisito"]) == "holograma verificacion vigente":
                    if respuesta == "Sí":
                        fecha_previa = date.fromisoformat(previa["fecha_vencimiento"]) if previa.get("fecha_vencimiento") else None
                        periodos = ["1er semestre", "2do semestre"]
                        anios = list(range(min(date.today().year + 1, 2100), 1989, -1)) + list(range(min(date.today().year + 1, 2100) + 1, 2101))
                        # Se conserva el campo DATE existente: junio/diciembre representan los dos semestres.
                        col_periodo, col_anio = st.columns(2)
                        periodo = col_periodo.selectbox(
                            "Semestre", periodos,
                            index=periodos.index(previa["semestre_holograma"]) if previa.get("semestre_holograma") in periodos else ((0 if fecha_previa.month <= 6 else 1) if fecha_previa else None),
                            key=f"semestre_{clave}", placeholder="Selecciona"
                        )
                        anio = col_anio.selectbox(
                            "Año del holograma", anios,
                            index=anios.index(previa["anio_holograma"]) if previa.get("anio_holograma") in anios else (anios.index(fecha_previa.year) if fecha_previa and fecha_previa.year in anios else None),
                            key=f"anio_holograma_{clave}", placeholder="Selecciona"
                        )
                        if periodo is not None and anio is not None:
                            fecha = date(anio, 6 if periodo == periodos[0] else 12, 30 if periodo == periodos[0] else 31)
                elif r["requiere_fecha"]:

                    fecha = st.date_input(
                        r["nombre_campo_fecha"] or "Fecha",
                        value=date.fromisoformat(previa["fecha_vencimiento"]) if previa.get("fecha_vencimiento") else None,
                        format="DD/MM/YYYY",
                        min_value=date(1990, 1, 1),
                        max_value=date(2100, 12, 31),
                        key=f"fecha_{clave}"
                    )

                observacion = st.text_input(
                    "Observaciones (opcional)",
                    value=previa.get("observaciones") or "",
                    key=f"obs_{clave}"
                )

                respuestas.append({
                    "requisito_id": r["id"],
                    "respuesta": {
                        "Sí": True,
                        "No": False,
                        "No aplica": None,
                        None: None
                    }[respuesta],
                    "no_aplica": respuesta == "No aplica",
                    "fecha_vencimiento": (
                        fecha.isoformat()
                        if fecha and respuesta == "Sí" else None
                    ),
                    "observaciones": observacion
                })

                valores_borrador.append({**respuestas[-1], "fecha_vencimiento": fecha.isoformat() if fecha else None})
                if normalizar_texto(r["requisito"]) == "holograma verificacion vigente" and respuesta == "Sí":
                    valores_borrador[-1].update({"semestre_holograma": periodo, "anio_holograma": anio})
                st.divider()

            observaciones_generales = st.text_area(
                "Observaciones generales", value=borrador.get("observaciones", ""), key=f"obs_general_{serie}_{sucursal_id}_{st.session_state.get('captura_version', 0)}"
            )

            faltantes = [req["requisito"] for req, r in zip(requisitos, respuestas) if r["respuesta"] is None and not r["no_aplica"]]
            faltantes_periodo = [req["requisito"] for req, r in zip(requisitos, respuestas)
                                 if normalizar_texto(req["requisito"]) == "holograma verificacion vigente"
                                 and r["respuesta"] is True and not r["fecha_vencimiento"]]
            if faltantes_periodo:
                st.warning("Selecciona el semestre y el año del holograma de verificación.")
            st.progress((len(requisitos)-len(faltantes))/len(requisitos), text=f"{len(requisitos)-len(faltantes)} de {len(requisitos)} contestadas")
            if faltantes:
                st.warning("Falta contestar: " + ", ".join(faltantes))
            guardar = st.button("Guardar checklist", disabled=bool(faltantes or faltantes_periodo), type="primary")

        contenido_borrador = {"respuestas": valores_borrador, "observaciones": observaciones_generales}
        if borrador_ok and contenido_borrador != borrador:
            try:
                db.table("checklist_borradores").upsert({"usuario_id": usuario_id, "serie": serie, "sucursal_id": sucursal_id, "contenido": contenido_borrador, "actualizado": datetime.now().astimezone().isoformat()}, on_conflict="usuario_id,serie,sucursal_id").execute()
            except Exception:
                borrador_ok = False
        if borrador_ok:
            st.caption("Borrador sincronizado. Puedes recuperarlo al volver a iniciar sesión.")
        else:
            st.warning("No se pudo sincronizar el borrador. Guarda el checklist antes de salir.")

        if guardar:

            sin_revisar = sum(
                r["respuesta"] is None and not r["no_aplica"]
                for r in respuestas
            )

            pendientes = sum(
                r["respuesta"] is False
                for r in respuestas
            )

            if sin_revisar:
                st.warning("Responde todos los requisitos antes de guardar.")
                st.stop()
            elif pendientes:
                estatus = "Con pendientes"
            else:
                estatus = "Completo"

            revision = {
                "serie": serie,
                "placa": mostrar(unidad["Placa"]),
                "linea": mostrar(unidad["Linea"]),
                "version": mostrar(unidad["Version"]),
                "modelo": mostrar(unidad["Modelo"]),
                "unidad_negocio": mostrar(
                    unidad["Unidad de Negocio"]
                ),
                "nombre_cliente": mostrar(
                    unidad["Nombre Cliente"]
                ),
                "almacen": mostrar(unidad["Almacen"]),
                "usuario": nombre_usuario,
                "usuario_id": usuario_id,
                "sucursal_id": sucursal_id,
                "estatus": estatus,
                "observaciones": observaciones_generales
            }

            try:
                resultado = db.rpc("guardar_checklist_atomico", {"p_revision": revision, "p_respuestas": respuestas}).execute()
                try:
                    db.table("checklist_borradores").delete().eq("usuario_id", usuario_id).eq("serie", serie).eq("sucursal_id", sucursal_id).execute()
                except Exception:
                    pass
                st.session_state["guardado_ok"] = f"Checklist guardado correctamente. Registro: {resultado.data}. Pulsa Nueva revisión para continuar."
                st.rerun()
            except Exception:
                st.error("No se confirmó el guardado. Revisa el historial antes de reintentar.")

# =====================================
# HISTORIAL
# =====================================

elif modulo == "Historial":

    st.subheader("📚 Historial de checklists")

    try:
        revisiones = consultar_tabla("checklist_revisiones")
        requisitos = consultar_tabla("checklist_requisitos")
        df = pd.DataFrame(revisiones)

        if df.empty:
            st.info("No hay registros disponibles.")
        else:
            df["Sucursal"] = df["sucursal_id"].map(mapa_sucursales).fillna("Sin información")
            df["Fecha de revisión"] = pd.to_datetime(df["fecha_revision"], utc=True, errors="coerce", format="mixed").dt.tz_convert("America/Mexico_City").dt.tz_localize(None)
            df = df.sort_values("Fecha de revisión", ascending=False)
            c1, c2, c3 = st.columns(3)
            a, b, c = st.columns(3)
            texto = a.text_input("Serie o placa")
            suc = b.selectbox("Sucursal", ["Todas"] + sorted(df["Sucursal"].unique().tolist()))
            df_capturistas = df if suc == "Todas" else df[df["Sucursal"].eq(suc)]
            capt = c.selectbox("Capturista", ["Todos"] + sorted(df_capturistas["usuario"].dropna().unique().tolist()))
            a, b, c = st.columns(3)
            estado = a.selectbox("Estatus", ["Todos"] + sorted(df["estatus"].dropna().unique().tolist()))
            desde = b.date_input("Fecha inicial", value=None, format="DD/MM/YYYY")
            hasta = c.date_input("Fecha final", value=None, format="DD/MM/YYYY")
            if desde and hasta and desde > hasta:
                st.warning("La fecha inicial debe ser anterior o igual a la final.")
                st.stop()
            if texto.strip():
                t = texto.strip()
                df = df[df["serie"].str.contains(t, case=False, regex=False, na=False) | df["placa"].str.contains(t, case=False, regex=False, na=False)]
            if suc != "Todas":
                df = df[df["Sucursal"].eq(suc)]
            if capt != "Todos":
                df = df[df["usuario"].eq(capt)]
            if estado != "Todos":
                df = df[df["estatus"].eq(estado)]
            if desde:
                df = df[df["Fecha de revisión"] >= pd.Timestamp(desde)]
            if hasta:
                df = df[df["Fecha de revisión"] < pd.Timestamp(hasta) + pd.Timedelta(days=1)]
            c1.metric("Revisiones", len(df))
            c2.metric("Completas", int(df["estatus"].eq("Completo").sum()))
            c3.metric("No completas", int(df["estatus"].ne("Completo").sum()))
            respuestas = consultar_por_revisiones("checklist_respuestas", df["id"])
            concentrado = construir_concentrado(df, respuestas, requisitos)
            snapshots = consultar_por_revisiones("checklist_asig", df["id"])
            por_revision = {}
            for f in snapshots:
                por_revision.setdefault(f["revision_id"], []).append(f)
            concentrado["ASIG al guardar"] = [" | ".join(f["folio"]+" ("+f["situacion"]+")" for f in por_revision.get(i, [])) for i in concentrado["ID revisión"]]
            concentrado["Trámites ASIG al guardar"] = [" | ".join(f["folio"]+": "+(", ".join(f["datos_asig"].get("tramites") or []) or f["datos_asig"].get("conceptos") or "Sin detalle") for f in por_revision.get(i, [])) for i in concentrado["ID revisión"]]
            st.caption("ASIG históricos: una celda vacía puede corresponder a una revisión anterior a la implementación o sin folios.")
            st.caption(f"{len(concentrado):,} revisiones encontradas")
            mostrar_tabla("Historial_checklists.xlsx", tabla_visible(concentrado), hide_index=True, use_container_width=True,
                         column_config=config_tabla(tabla_visible(concentrado)))
    except Exception:
        st.error("No fue posible consultar el historial.")

# =====================================
# DASHBOARD
# =====================================

elif modulo == "Dashboard":
    st.subheader("Resumen ejecutivo | Control documental")
    colores = {"SÍ": "#004876", "NO": "#FFB700", "NO APLICA": "#D2DCEB",
               "SIN REVISAR": "#8493AD", "SIN REGISTRO": "#8493AD",
               "Completo": "#004876", "Con pendientes": "#FFB700",
               "No aplica": "#D2DCEB"}
    try:
        df = pd.DataFrame(consultar_tabla("checklist_revisiones"))
        respuestas = consultar_tabla("checklist_respuestas")
        requisitos = consultar_tabla("checklist_requisitos")
        activos = sorted([r for r in requisitos if r.get("activo")], key=lambda r: (r.get("orden") or 0, r["id"]))
        if df.empty or not activos:
            st.info("No hay revisiones o requisitos activos disponibles.")
            st.stop()
        df["Sucursal"] = df["sucursal_id"].map(mapa_sucursales).fillna("Sin información")
        df["Unidad de negocio"] = (
            df["unidad_negocio"]
            .fillna("Sin información")
            .astype(str)
            .str.strip()
            .replace("", "Sin información")
        )
        df["Fecha de revisión"] = pd.to_datetime(df["fecha_revision"], utc=True, errors="coerce", format="mixed").dt.tz_convert("America/Mexico_City").dt.tz_localize(None)
        ids_vigentes = set()
        offset = 0
        while True:
            bloque = db.rpc("revisiones_vigentes_autorizadas").order("id").range(offset, offset+499).execute().data
            ids_vigentes.update(r["id"] for r in bloque)
            if len(bloque) < 500: break
            offset += 500
        historial_visible = df.copy()
        df = df[df["id"].isin(ids_vigentes)]
        ult = df.sort_values(["Fecha de revisión", "id"], na_position="first").drop_duplicates("serie", keep="last").copy()
        lookup = {(r["revision_id"], r["requisito_id"]): r for r in respuestas}
        nombres = {r["id"]: r["requisito"] for r in activos}
        largo = pd.DataFrame([{"id": i, "Sucursal": sucursal, "Requisito": nombres[r["id"]], "Respuesta": estado_respuesta(lookup.get((i,r["id"])))} for i,sucursal in zip(ult["id"],ult["Sucursal"]) for r in activos], columns=["id", "Sucursal", "Requisito", "Respuesta"])
        es_antra = largo["Requisito"].map(permite_no_aplica).astype(bool)
        ids_no_aplica = set(largo.loc[es_antra & largo["Respuesta"].eq("NO APLICA"), "id"])
        # Respuestas históricas no permitidas requieren revisión, sin alterar la BD.
        largo.loc[~es_antra & largo["Respuesta"].eq("NO APLICA"), "Respuesta"] = "SIN REVISAR"
        def clasificar(g):
            estados = set(g["Respuesta"])
            if "NO" in estados: return "Con pendientes"
            if estados & {"SIN REVISAR", "SIN REGISTRO"}: return "Con pendientes"
            if estados == {"NO APLICA"}: return "Con pendientes"
            return "Completo"
        ult["Resultado"] = ult["id"].map({i: clasificar(g) for i,g in largo.groupby("id")})
        def limpiar_dashboard():
            for k, v in {"dash_serie":"", "dash_suc":"Todas", "dash_capt":"Todos", "dash_unidad_negocio":"Todas", "dash_resultado":"Todos", "dash_doc":"Todos", "dash_desde":None, "dash_hasta":None}.items():
                st.session_state[k] = v
            st.session_state.pop("dash_filtro", None)
            st.session_state["dash_reset"] = st.session_state.get("dash_reset", 0) + 1
        def cambiar_filtros_dashboard():
            st.session_state.pop("dash_filtro", None)
            st.session_state.pop("unidad_detalle", None)
            st.session_state["dash_reset"] = st.session_state.get("dash_reset", 0) + 1
        a,b,c = st.columns(3)
        texto = a.text_input("Serie o placa", key="dash_serie", on_change=cambiar_filtros_dashboard)
        suc = b.selectbox("Sucursal", ["Todas"] + sorted(ult["Sucursal"].unique()), key="dash_suc", on_change=cambiar_filtros_dashboard)
        capturas = ult if suc == "Todas" else ult[ult["Sucursal"].eq(suc)]
        opciones_capt = ["Todos"] + sorted(capturas["usuario"].dropna().unique())
        if st.session_state.get("dash_capt") not in opciones_capt:
            st.session_state["dash_capt"] = "Todos"
        capt = c.selectbox("Capturista", opciones_capt, key="dash_capt", on_change=cambiar_filtros_dashboard)

        # Las opciones de Unidad de negocio respetan primero la sucursal
        # y el capturista seleccionados, igual que el filtro de capturista.
        base_unidad_negocio = ult.copy()
        if suc != "Todas":
            base_unidad_negocio = base_unidad_negocio[base_unidad_negocio["Sucursal"].eq(suc)]
        if capt != "Todos":
            base_unidad_negocio = base_unidad_negocio[base_unidad_negocio["usuario"].eq(capt)]
        opciones_unidad_negocio = ["Todas"] + sorted(
            base_unidad_negocio["Unidad de negocio"].dropna().unique().tolist()
        )
        if st.session_state.get("dash_unidad_negocio") not in opciones_unidad_negocio:
            st.session_state["dash_unidad_negocio"] = "Todas"
        unidad_negocio = st.selectbox(
            "Unidad de Negocio",
            opciones_unidad_negocio,
            key="dash_unidad_negocio",
            on_change=cambiar_filtros_dashboard
        )

        a,b,c = st.columns(3)
        if st.session_state.get("dash_resultado") not in ["Todos","Completo","Con pendientes","No aplica"]:
            st.session_state["dash_resultado"] = "Todos"
        resultado = a.selectbox("Situación general", ["Todos","Completo","Con pendientes","No aplica"], key="dash_resultado", on_change=cambiar_filtros_dashboard)
        desde = b.date_input("Fecha inicial", value=None, format="DD/MM/YYYY", key="dash_desde", on_change=cambiar_filtros_dashboard)
        hasta = c.date_input("Fecha final", value=None, format="DD/MM/YYYY", key="dash_hasta", on_change=cambiar_filtros_dashboard)
        doc = st.selectbox("Documento pendiente", ["Todos"]+list(dict.fromkeys(nombres.values())), key="dash_doc", on_change=cambiar_filtros_dashboard)
        st.button("Limpiar filtros", on_click=limpiar_dashboard)
        if desde and hasta and desde > hasta:
            st.warning("Revisa el periodo seleccionado.")
            st.stop()
        if texto.strip():
            t = texto.strip()
            ult = ult[ult["serie"].str.contains(t, case=False, regex=False, na=False) | ult["placa"].str.contains(t, case=False, regex=False, na=False)]
        if suc != "Todas": ult = ult[ult["Sucursal"].eq(suc)]
        if capt != "Todos": ult = ult[ult["usuario"].eq(capt)]
        if unidad_negocio != "Todas":
            ult = ult[ult["Unidad de negocio"].eq(unidad_negocio)]
        if desde: ult = ult[ult["Fecha de revisión"] >= pd.Timestamp(desde)]
        if hasta: ult = ult[ult["Fecha de revisión"] < pd.Timestamp(hasta) + pd.Timedelta(days=1)]
        if resultado == "No aplica":
            ult = ult[ult["id"].isin(ids_no_aplica)]
        elif resultado != "Todos":
            ult = ult[ult["Resultado"].eq(resultado)]
        if doc != "Todos": ult = ult[ult["id"].isin(largo.loc[largo["Requisito"].eq(doc) & largo["Respuesta"].eq("NO"), "id"])]
        largo = largo[largo["id"].isin(ult["id"])]
        metricas = st.container()
        pendientes_base = []
        hoy = pd.Timestamp.now(tz="America/Mexico_City").tz_localize(None).normalize()
        for _, unidad in ult.iterrows():
            historial = historial_visible[historial_visible["serie"] == unidad["serie"]].sort_values(["Fecha de revisión", "id"], ascending=False)
            for req in activos:
                if estado_respuesta(lookup.get((unidad["id"], req["id"]))) != "NO":
                    continue
                inicio = unidad["Fecha de revisión"]
                for _, anterior in historial.iterrows():
                    if estado_respuesta(lookup.get((anterior["id"], req["id"]))) != "NO":
                        break
                    inicio = anterior["Fecha de revisión"]
                pendientes_base.append({"id": unidad["id"], "Serie": unidad["serie"], "Placa": unidad["placa"], "Línea": unidad["linea"], "Modelo": unidad["modelo"], "Cliente": unidad["nombre_cliente"], "Unidad de negocio": unidad["unidad_negocio"], "Almacén": unidad["almacen"], "Sucursal": unidad["Sucursal"], "Responsable": unidad["usuario"], "Fecha de revisión": unidad["Fecha de revisión"], "Pendiente": req["requisito"], "Detectado desde (historial visible)": inicio, "Días de pendiente": (hoy-inicio.normalize()).days if pd.notna(inicio) else None})
        rangos = ["0 a 7 días", "8 a 15 días", "16 a 30 días", "Más de 30 días"]
        for fila in pendientes_base:
            dias = fila["Días de pendiente"]
            fila["Rango"] = (rangos[0] if dias <= 7 else rangos[1] if dias <= 15 else rangos[2] if dias <= 30 else rangos[3]) if pd.notna(dias) else "Sin fecha"
        asig_actual = []
        series_visibles = ult["serie"].unique().tolist()
        for inicio_asig in range(0, len(series_visibles), 100):
            lote = series_visibles[inicio_asig:inicio_asig+100]
            offset_asig = 0
            while True:
                bloque = db.table("atenciones_vehiculo").select("id,serie,folio,situacion,tramites,conceptos,fecha_creacion,fecha_registro,fecha_conclusion,origen,registrado_por,concluido_por,estado_atencion,observaciones").in_("serie",lote).order("id").range(offset_asig,offset_asig+499).execute().data or []
                asig_actual.extend(bloque)
                if len(bloque)<500: break
                offset_asig += 500
        abiertos_asig = [f for f in asig_actual if f.get("situacion")=="Abierto"]
        concluidos_asig = [f for f in asig_actual if f.get("situacion")=="Concluido"]
        asociaciones = {(f["serie"],normalizar_texto(t)) for f in abiertos_asig for t in (f.get("tramites") or [])}
        sin_asig = [f for f in pendientes_base if (f["Serie"],normalizar_texto(f["Pendiente"])) not in asociaciones]
        def aplicar_seleccion(tipo=None, valores=()):
            if tipo and st.session_state.get("dash_filtro") == (tipo, tuple(valores)):
                tipo = None
            st.session_state.pop("unidad_detalle", None)
            st.session_state["subir_detalle"] = bool(tipo)
            if tipo:
                st.session_state["dash_filtro"] = (tipo, tuple(valores))
            else:
                st.session_state.pop("dash_filtro", None)
            st.session_state["dash_reset"] = st.session_state.get("dash_reset", 0) + 1
        st.markdown("<div id='detalle-unidades'></div>", unsafe_allow_html=True)
        st.markdown("### Detalle de unidades")
        if st.session_state.pop("subir_detalle", False):
            components.html("""<script>try {const d=window.parent.document; const e=d.getElementById('detalle-unidades'); if(e)e.scrollIntoView({behavior:'smooth',block:'start'});}catch(e){}</script>""", height=0)
        st.button("Limpiar selección de gráfica", on_click=aplicar_seleccion)
        filtro=st.session_state.get("dash_filtro")
        detalle=ult.copy()
        if filtro:
            tipo, valores=filtro
            if tipo=="documento":
                ids=largo.loc[(largo["Requisito"]==valores[0]) & (largo["Respuesta"]==valores[1]),"id"]
                detalle=detalle[detalle["id"].isin(ids)]
            elif tipo=="general":
                detalle=detalle[detalle["Resultado"]==valores[0]]
            elif tipo=="asig":
                series_asig = {f["serie"] for f in (abiertos_asig if valores[0]=="Abiertos" else concluidos_asig)} if valores[0]!="Sin vínculo" else {f["Serie"] for f in sin_asig}
                detalle=detalle[detalle["serie"].isin(series_asig)]
            elif tipo=="antiguedad":
                detalle=detalle[detalle["id"].isin([f["id"] for f in pendientes_base if f["Rango"]==valores[0]])]
            else:
                detalle=detalle[(detalle["Sucursal"]==valores[0]) & (detalle["Resultado"]==valores[1])]
            st.caption("Selección: " + " · ".join(valores))
        ult = detalle.copy()
        largo = largo[largo["id"].isin(ult["id"])]
        ids = set(ult["id"])
        series = set(ult["serie"])
        pendientes_base = [f for f in pendientes_base if f["id"] in ids and (doc == "Todos" or f["Pendiente"] == doc)]
        abiertos_asig = [f for f in abiertos_asig if f["serie"] in series]
        concluidos_asig = [f for f in concluidos_asig if f["serie"] in series]
        sin_asig = [f for f in sin_asig if f["id"] in ids and (doc == "Todos" or f["Pendiente"] == doc)]
        with metricas:
            n = len(ult); completos = int(ult["Resultado"].eq("Completo").sum()); pendientes = int(ult["Resultado"].eq("Con pendientes").sum())
            aplicables = n
            a,b,c,d = st.columns(4)
            a.metric("Total de unidades", f"{n:,}")
            b.metric("Cumplimiento general", f"{completos/aplicables:.1%}" if aplicables else "N/A")
            c.metric("Unidades completas", f"{completos:,}")
            d.metric("Unidades con pendientes", f"{pendientes:,}")
            st.caption("Última revisión global por serie. Todos los indicadores corresponden a la selección. No aplica filtra unidades con al menos un permiso ANTRA no aplicable, sin afectar su cumplimiento. Los documentos sin revisar o sin registro se consideran pendientes.")
        if ult.empty:
            st.info("No hay unidades para los filtros seleccionados.")
            st.stop()
        if filtro and filtro[0]=="asig":
            visibles=set(detalle["serie"])
            if filtro[1][0]=="Sin vínculo":
                filas_det=[{k:v for k,v in f.items() if k!="id"} for f in sin_asig if f["Serie"] in visibles]
            else:
                folios_det = [f for f in (abiertos_asig if filtro[1][0]=="Abiertos" else concluidos_asig) if f["serie"] in visibles]
                responsables = {}
                for serie in sorted({f["serie"] for f in folios_det if f.get("registrado_por") or f.get("concluido_por")}):
                    responsables.update({p["id"]: p["nombre"] for p in (db.rpc("responsables_asig", {"p_serie": serie}).execute().data or [])})
                filas_det = tabla_asig(folios_det, responsables).to_dict("records")
                filas_det = [{"Serie": f["serie"], **r} for f,r in zip(folios_det, filas_det)]
            if filas_det:
                mostrar_tabla("Seguimiento_ASIG.xlsx", pd.DataFrame(filas_det),hide_index=True,use_container_width=True,column_config=config_tabla(pd.DataFrame(filas_det)))
        concentrado=construir_concentrado(detalle,respuestas,requisitos)
        concentrado["Situación actual"] = detalle["Resultado"].to_numpy()
        for etiqueta, filas_asig in [("ASIG abiertos actuales", abiertos_asig), ("ASIG concluidos actuales", concluidos_asig)]:
            por_serie = {}
            for f in filas_asig:
                por_serie.setdefault(f["serie"], []).append(f["folio"])
            concentrado[etiqueta] = concentrado["Serie"].map(lambda serie: " | ".join(por_serie.get(serie, [])))
        mostrar_tabla("Dashboard.xlsx", tabla_visible(concentrado),hide_index=True,use_container_width=True,column_config=config_tabla(tabla_visible(concentrado)))
        if not concentrado.empty:
            series_detalle = detalle["serie"].tolist()
            if st.session_state.get("unidad_detalle") not in series_detalle:
                st.session_state.pop("unidad_detalle", None)
            serie_elegida = st.selectbox("Unidad para consultar", series_detalle, key="unidad_detalle")
            st.code(serie_elegida, language=None)
            if consulta_general:
                def abrir_asig():
                    st.session_state["gestion_asig_busqueda"] = serie_elegida
                    st.session_state["modulo"] = "Gestión ASIG"
                st.button("Abrir gestión ASIG", on_click=abrir_asig)
            if puede_capturar:
                def abrir_checklist():
                    st.session_state.pop("guardado_ok", None)
                    st.session_state["captura_version"] = st.session_state.get("captura_version", 0) + 1
                    st.session_state["serie_para_abrir"] = serie_elegida
                    st.session_state.pop("busqueda_serie", None)
                    st.session_state["modulo"] = "Capturar checklist"
                st.button("Abrir checklist", on_click=abrir_checklist)
        pendientes_excel = [{k:v for k,v in fila.items() if k != "id"} for fila in pendientes_base if fila["id"] in set(detalle["id"]) and (doc == "Todos" or fila["Pendiente"] == doc) and (not filtro or filtro[0] != "antiguedad" or fila["Rango"] == filtro[1][0]) and (not filtro or filtro[0] != "documento" or fila["Pendiente"] == filtro[1][0])]
        if pendientes_excel:
            mostrar_tabla("Pendientes.xlsx", pd.DataFrame(pendientes_excel)[["Serie", "Placa", "Pendiente", "Días de pendiente"]], hide_index=True, use_container_width=True)
        st.divider()
        def estilo(fig, altura=190):
            fig.update_layout(height=altura, margin=dict(l=8,r=12,t=12,b=8) if not any(getattr(t,"orientation",None)=="h" for t in fig.data) else dict(l=16,r=24,t=32,b=38), font=dict(size=16, color="#111111", family="Montserrat, Century Gothic, Arial, sans-serif"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title_text="", hoverlabel=dict(bgcolor="white", font_size=14, font_family="Montserrat, Arial, sans-serif"))
            return fig
        def seleccion(fig, key, destino, altura=190):
            def al_seleccionar():
                evento = st.session_state.get(key, {})
                puntos = evento.get("selection", {}).get("points", [])
                if puntos:
                    datos = puntos[-1].get("customdata")
                    if datos is not None and len(datos):
                        aplicar_seleccion(destino, datos)
                elif st.session_state.get("dash_filtro", (None,))[0] == destino:
                    aplicar_seleccion()
            return st.plotly_chart(estilo(fig, altura), theme=None, use_container_width=True, config={"displayModeBar":False},
                                   key=key, on_select=al_seleccionar, selection_mode="points")
        st.markdown("**Situación documental**")
        conteo = ult["Resultado"].value_counts().rename_axis("Resultado").reset_index(name="Unidades")
        fig = px.pie(conteo, names="Resultado", values="Unidades", hole=.68, color="Resultado", color_discrete_map=colores)
        fig.update_traces(textinfo="none", marker=dict(line=dict(color="#FFFFFF", width=2)))
        fig.add_annotation(text=f"<b>{n:,}</b><br><span style='font-size:12px'>Unidades</span>", x=.5,y=.5,showarrow=False,font_size=28)
        fig.update_layout(showlegend=False)
        st.plotly_chart(estilo(fig), theme=None, use_container_width=True, config={"displayModeBar":False})
        botones_general = st.columns(len(conteo))
        for boton, estado, cantidad in zip(botones_general, conteo["Resultado"], conteo["Unidades"]):
            boton.button(f"{estado}: {cantidad}", key=f"general_{estado}", use_container_width=True,
                      on_click=aplicar_seleccion, args=("general", (estado,)), type="primary" if filtro == ("general", (estado,)) else "secondary")
        st.markdown("### Seguimiento ASIG")
        cols = st.columns(3)
        for col, etiqueta, valor, cantidad in zip(cols,["ASIG abiertos","ASIG concluidos","Pendientes sin ASIG vinculado"],["Abiertos","Concluidos","Sin vínculo"],[len(abiertos_asig),len(concluidos_asig),len(sin_asig)]):
            col.metric(etiqueta,cantidad)
            col.button("Ver unidades",key="asig_dash_"+valor,on_click=aplicar_seleccion,args=("asig",(valor,)),type="primary" if filtro==("asig",(valor,)) else "secondary",use_container_width=True)
        st.caption("Folios actuales de las unidades filtradas. Los conceptos libres del Excel no se consideran vínculos documentales confirmados.")
        st.markdown("### Cumplimiento por documento")
        st.caption("Pulsa los botones debajo de cada dona o selecciona una barra para actualizar el detalle superior.")
        for inicio in range(0,len(activos),4):
            cols = st.columns(4)
            for col,r in zip(cols,activos[inicio:inicio+4]):
                with col:
                    nombre = nombres[r["id"]]
                    g = largo[largo["Requisito"] == nombre]["Respuesta"].value_counts()
                    si=int(g.get("SÍ",0)); no=int(g.get("NO",0)); na=int(g.get("NO APLICA",0))
                    pct=f"{si/(n-na):.0%}" if n>na else "N/A"
                    st.markdown(f"**{nombre}**")
                    fig=go.Figure(go.Pie(labels=["SÍ","NO","NO APLICA"],values=[si,no,na],hole=.72,marker_colors=[colores["SÍ"],colores["NO"],colores["NO APLICA"]],textinfo="none",sort=False))
                    fig.add_annotation(text=f"<b>{pct}</b>",x=.5,y=.5,showarrow=False,font_size=30)
                    fig.update_layout(showlegend=False)
                    fig.update_traces(marker=dict(line=dict(color="#FFFFFF", width=2)))
                    fig = estilo(fig,150)
                    fig.update_layout(margin=dict(l=4,r=4,t=4,b=4), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig,theme=None,use_container_width=True,key=f"doc_{r['id']}",config={"displayModeBar":False})
                    estados_doc = ["SÍ", "NO"] + (["NO APLICA"] if permite_no_aplica(nombre) else [])
                    botones = st.columns(len(estados_doc))
                    for boton, estado, cantidad in zip(botones, estados_doc, [si,no,na]):
                        boton.button(f"{'N/A' if estado == 'NO APLICA' else estado}: {cantidad}", use_container_width=True, key=f"doc_sel_{r['id']}_{estado}",
                                     on_click=aplicar_seleccion, args=("documento", (nombre,estado)), type="primary" if filtro == ("documento", (nombre,estado)) else "secondary")
        st.markdown("### Comparativo por sucursal")
        resumen=ult.groupby(["Sucursal","Resultado"]).size().reset_index(name="Unidades")
        fig=px.bar(resumen,y="Sucursal",x="Unidades",orientation="h",color="Resultado",color_discrete_map=colores,text="Unidades",custom_data=["Sucursal","Resultado"])
        fig.update_traces(textposition="inside", textangle=0, textfont=dict(size=15), insidetextanchor="middle")
        for tr in fig.data:
            tr.textfont.color = "white" if tr.name == "Completo" else "#213769"
        fig.update_layout(uniformtext_minsize=10, uniformtext_mode="hide")
        fig.update_layout(barmode="stack", legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(size=13)))
        fig.update_xaxes(title=None, tickformat="d", tickmode="auto", nticks=6, tickfont=dict(size=12), automargin=True)
        fig.update_yaxes(title=None, automargin=True, tickfont=dict(size=13))
        registrar_memoria("dashboard calculado")
        seleccion(fig,f"dash_barras_{st.session_state.get('dash_reset',0)}","sucursal", altura=max(210, 40*resumen["Sucursal"].nunique()+100))
        with st.expander("Antigüedad de pendientes"):
            st.caption("Pendientes documentales, no unidades únicas. Antigüedad según historial autorizado visible.")
            cols = st.columns(4)
            for col, rango in zip(cols, rangos):
                filas = [f for f in pendientes_base if f["Rango"] == rango]
                with col:
                    st.markdown(f"**{rango}**")
                    st.markdown(f"<span style='font-size:26px;font-weight:700;color:#213769'>{len(filas):,}</span> <span style='font-size:13px'>pendientes</span>", unsafe_allow_html=True)
                    st.caption(f"{len({f['id'] for f in filas})} unidades")
                    st.button("Ver unidades", key=f"edad_{rango}", use_container_width=True, disabled=not filas, on_click=aplicar_seleccion, args=("antiguedad", (rango,)), type="primary" if filtro == ("antiguedad", (rango,)) else "secondary")
            sin_fecha = sum(f["Rango"] == "Sin fecha" for f in pendientes_base)
            if sin_fecha: st.caption(f"Pendientes sin fecha: {sin_fecha}")
    except Exception:
        st.error("No fue posible cargar el dashboard. Verifica la conexión y las versiones de Streamlit y Plotly.")

# =====================================
# CARGA DE ASIG
# =====================================

elif modulo == "Gestión ASIG" and consulta_general:
    st.subheader("Gestión de ASIG")
    try:
        base = cargar_base()
        texto = normalizar_serie(st.text_input("Serie completa, últimos 9 caracteres o placa", key="gestion_asig_busqueda"))
        if len(texto) >= 9:
            encontrados = base[base["Serie"].str.endswith(texto) if len(texto)==9 else base["Serie"].eq(texto)]
            if encontrados.empty:
                st.warning("Unidad no encontrada.")
            else:
                serie = st.selectbox("Unidad", encontrados["Serie"].unique().tolist())
                panel_asig(serie, True, "gestion")
    except Exception:
        st.error("No fue posible consultar o guardar los ASIG.")

elif modulo == "Carga de ASIG" and consulta_general:

    st.subheader("📂 Actualización de folios ASIG")

    st.info(
        "El Excel debe contener Serie del Vehículo, "
        "Folio, Estado de atención, Conceptos y Fecha de creación."
    )

    archivo = st.file_uploader(
        "Selecciona el archivo Excel",
        type=["xlsx"]
    )

    if archivo:

        try:

            df = pd.read_excel(
                archivo,
                dtype=str
            ).fillna("")

            df.columns = [
                normalizar_texto(c)
                for c in df.columns
            ]

            columnas = [
                "serie del vehiculo",
                "folio",
                "estado de atencion",
                "conceptos",
                "fecha de creacion"
            ]

            faltantes = [
                c for c in columnas
                if c not in df.columns
            ]

            if faltantes:
                st.error(
                    "Columnas faltantes: "
                    + ", ".join(faltantes)
                )
                st.stop()

            df = df[columnas].copy()

            df.columns = [
                "serie",
                "folio",
                "estado_atencion",
                "conceptos",
                "fecha_creacion"
            ]

            df["serie"] = df["serie"].apply(
                normalizar_serie
            )

            df["folio"] = (
                df["folio"].str.strip().str.upper()
            )

            df["estado_atencion"] = (
                df["estado_atencion"].str.strip()
            )

            df = df[
                (df["serie"] != "") &
                (df["folio"] != "") &
                (df["estado_atencion"] != "")
            ]

            df = df.drop_duplicates(
                subset=["serie", "folio"],
                keep="last"
            )

            fechas_originales = df["fecha_creacion"].copy()
            df["fecha_creacion"] = fechas_originales.apply(interpretar_fecha)
            invalidas = fechas_originales.astype(str).str.strip().ne("") & df["fecha_creacion"].isna()
            df["conceptos"] = df["conceptos"].str.strip()
            st.metric("Folios válidos", len(df))
            st.caption(f"Folios sin fecha de creación: {df['fecha_creacion'].isna().sum():,}")
            if invalidas.any():
                st.error(f"Hay {invalidas.sum():,} fechas no reconocidas. Corrige el Excel antes de cargarlo.")
                mostrar_tabla("Fechas_ASIG_invalidas.xlsx", df.loc[invalidas, ["serie", "folio"]].assign(fecha_original=fechas_originales[invalidas]), hide_index=True)
                st.stop()
            if df.empty:
                st.warning("No hay folios válidos para cargar.")
                st.stop()

            st.caption(f"Folios para carga: {len(df):,}.")
            mostrar_tabla("Folios_ASIG.xlsx", 
                df.assign(fecha_creacion=lambda d: d["fecha_creacion"].map(fecha_asig)),
                hide_index=True
            )


            if st.button("💾 Actualizar folios en Supabase"):

                abiertos = {normalizar_texto(e) for e in ESTADOS_PERMITIDOS}
                cerrados = {normalizar_texto(e) for e in ["Orden de Servicio Cerrada por el gestor", "Orden de Servicio Cancelada"]}
                desconocidos = df[~df["estado_atencion"].map(normalizar_texto).isin(abiertos | cerrados)]
                if not desconocidos.empty:
                    st.error("Estados desconocidos: " + ", ".join(desconocidos["estado_atencion"].unique()))
                    st.stop()
                registros = df.to_dict("records")
                for r in registros:
                    r["situacion"] = "Abierto" if normalizar_texto(r["estado_atencion"]) in abiertos else "Concluido"

                for r in registros:
                    r["fecha_actualizacion"] = (
                        datetime.now().astimezone().isoformat()
                    )

                progreso = st.progress(0)

                for inicio in range(
                    0, len(registros), 500
                ):

                    bloque = registros[
                        inicio:inicio + 500
                    ]

                    db.table(
                        "atenciones_vehiculo"
                    ).upsert(
                        bloque,
                        on_conflict="serie,folio", default_to_null=False
                    ).execute()

                    progreso.progress(
                        min(
                            (inicio + len(bloque))
                            / len(registros),
                            1.0
                        )
                    )

                st.success(
                    f"{len(registros):,} folios actualizados."
                )

        except Exception:
            st.error(
                "No se completó la carga. "
                "Algunos bloques podrían haberse guardado."
            )

# =====================================
# ADMINISTRACIÓN
# =====================================

elif modulo == "Administración" and es_maestro:

    st.subheader("⚙️ Administración")
    if es_maestro:
        tab1, tab2 = st.tabs(["Usuarios", "Requisitos"])
    else:
        tab2 = st.container()

    if es_maestro:
        with tab1:
            try:
                privado = administrador_privado()
                usuarios = consultar_tabla("perfiles")
                asignaciones = []
                for inicio in range(0, 100000000, 500):
                    bloque = privado.table("usuario_sucursales").select("*").order("usuario_id").order("sucursal_id").range(inicio, inicio + 499).execute().data or []
                    asignaciones.extend(bloque)
                    if len(bloque) < 500:
                        break
                tabla_usuarios = pd.DataFrame([{
                    "Nombre": u["nombre"], "Usuario": u.get("usuario"), "Rol": u["rol"],
                    "Activo": u["activo"], "Sucursales": "Todas" if u["rol"] != "capturista" else ", ".join(mapa_sucursales.get(a["sucursal_id"], str(a["sucursal_id"])) for a in asignaciones if a["usuario_id"] == u["id"])
                } for u in usuarios], columns=["Nombre", "Usuario", "Rol", "Activo", "Sucursales"])
                mostrar_tabla("Usuarios.xlsx", tabla_usuarios, hide_index=True, use_container_width=True)
                if st.session_state.pop("mensaje_usuario", False):
                    st.success("Cambios guardados.")
                st.markdown("### Nuevo usuario")
                with st.form("alta_usuario", clear_on_submit=False):
                    nombre = st.text_input("Nombre completo")
                    login = st.text_input("Nombre de usuario")
                    clave = st.text_input("Contraseña inicial (mínimo 8 caracteres)", type="password")
                    rol = st.selectbox("Rol", ROLES, format_func=ETIQUETAS.get)
                    sedes = st.multiselect("Sucursales (obligatorio para capturistas)", list(mapa_sucursales), format_func=mapa_sucursales.get)
                    alta = st.form_submit_button("Crear usuario")
                if alta:
                    login = login.strip().lower()
                    if not nombre.strip() or not re.fullmatch(r"[a-z0-9_.-]+", login) or len(clave) < 8 or (rol == "capturista" and not sedes):
                        st.warning("Completa los datos, utiliza un usuario sin espacios y una contraseña de al menos 8 caracteres.")
                    elif any(u.get("usuario") == login for u in usuarios):
                        st.warning("El usuario ya existe.")
                    else:
                        privado = administrador_privado()
                        nuevo = privado.auth.admin.create_user({"email": f"{uuid.uuid4().hex}@casanova.example", "password": clave, "email_confirm": True}).user.id
                        try:
                            privado.table("perfiles").upsert({"id": nuevo, "nombre": nombre.strip(), "usuario": login, "rol": rol, "activo": False}).execute()
                            if sedes and rol == "capturista":
                                privado.table("usuario_sucursales").insert([{"usuario_id": nuevo, "sucursal_id": x} for x in sedes]).execute()
                            privado.table("perfiles").update({"activo": True}).eq("id", nuevo).execute()
                        except Exception:
                            privado.table("perfiles").update({"activo": False}).eq("id", nuevo).execute()
                            st.error("Alta incompleta. Revisa la cuenta en Supabase antes de reintentar.")
                            st.stop()
                        st.session_state.mensaje_usuario = True
                        st.rerun()
                if usuarios:
                    st.markdown("### Editar usuario")
                    mapa = {u["id"]: u for u in usuarios}
                    elegido = st.selectbox("Seleccionar cuenta", list(mapa), format_func=lambda x: f'{mapa[x]["nombre"]} | {mapa[x].get("usuario")}')
                    u = mapa[elegido]
                    actuales = [a["sucursal_id"] for a in asignaciones if a["usuario_id"] == elegido and a["sucursal_id"] in mapa_sucursales]
                    with st.form(f"editar_usuario_{elegido}"):
                        nombre = st.text_input("Nombre", value=u["nombre"])
                        login = st.text_input("Usuario", value=u.get("usuario") or "")
                        rol = st.selectbox("Rol", ROLES, index=ROLES.index(u["rol"]), format_func=ETIQUETAS.get)
                        activo = st.checkbox("Cuenta activa", value=u["activo"])
                        sedes = st.multiselect("Sucursales", list(mapa_sucursales), default=actuales, format_func=mapa_sucursales.get)
                        clave = st.text_input("Nueva contraseña (dejar vacío para conservar)", type="password")
                        guardar = st.form_submit_button("Guardar usuario")
                    if guardar:
                        login = login.strip().lower()
                        if not nombre.strip() or not re.fullmatch(r"[a-z0-9_.-]+", login) or (clave and len(clave)<8) or (rol == "capturista" and not sedes):
                            st.warning("Revisa los datos y la longitud de la contraseña (8 caracteres).")
                        elif elegido == usuario_id and (not activo or rol != "maestro"):
                            st.warning("No puedes desactivar ni quitar tu propio rol de administrador.")
                        elif any(x["id"] != elegido and x.get("usuario") == login for x in usuarios):
                            st.warning("El nombre de usuario ya existe.")
                        else:
                            privado = administrador_privado()
                            cambios = {}
                            if clave: cambios["password"] = clave
                            if cambios: privado.auth.admin.update_user_by_id(elegido, cambios)
                            if elegido != usuario_id:
                                privado.table("perfiles").update({"activo": False}).eq("id", elegido).execute()
                            privado.table("usuario_sucursales").delete().eq("usuario_id", elegido).execute()
                            if rol == "capturista" and sedes:
                                privado.table("usuario_sucursales").insert([{"usuario_id": elegido, "sucursal_id": x} for x in sedes]).execute()
                            privado.table("perfiles").update({"nombre": nombre.strip(), "usuario": login, "rol": rol, "activo": activo}).eq("id", elegido).execute()
                            st.session_state.mensaje_usuario = True
                            st.rerun()
            except Exception as error:
                codigo = getattr(error, "code", None)
                estado = getattr(error, "status", None)
                st.error("No se completó la operación de usuarios. Revisa Secrets y los datos antes de reintentar.")
                st.caption(f"Diagnóstico: {type(error).__name__} | código: {codigo or 'no disponible'} | estado: {estado or 'no disponible'}")

    with tab2:

        try:

            requisitos = (
                db.table("checklist_requisitos")
                .select("*")
                .order("orden")
                .execute()
                .data
            )

            mostrar_tabla("Requisitos.xlsx", 
                pd.DataFrame(requisitos),
                hide_index=True
            )


            if requisitos:

                mapa = {
                    r["id"]: r
                    for r in requisitos
                }

                elegido = st.selectbox(
                    "Seleccionar requisito",
                    list(mapa.keys()),
                    format_func=lambda x: (
                        mapa[x]["requisito"]
                    )
                )

                actual = mapa[elegido]

                with st.form(
                    f"editar_requisito_{elegido}"
                ):

                    activo = st.checkbox(
                        "Requisito activo",
                        value=bool(actual["activo"])
                    )

                    orden = st.number_input(
                        "Orden",
                        min_value=1,
                        value=int(actual["orden"])
                    )

                    guardar = st.form_submit_button(
                        "Guardar cambios"
                    )

                if guardar:

                    db.table(
                        "checklist_requisitos"
                    ).update({
                        "activo": activo,
                        "orden": int(orden)
                    }).eq(
                        "id", elegido
                    ).execute()

                    st.rerun()

            st.markdown("### Agregar requisito")

            with st.form("nuevo_requisito"):

                categoria = st.text_input("Categoría")
                requisito = st.text_input("Requisito")
                requiere_fecha = st.checkbox(
                    "Solicitar fecha"
                )
                nombre_fecha = st.text_input(
                    "Nombre del campo de fecha"
                )

                orden = st.number_input(
                    "Orden del nuevo requisito",
                    min_value=1,
                    value=8
                )

                agregar = st.form_submit_button(
                    "Agregar requisito"
                )

            if agregar:

                if not categoria.strip() or not requisito.strip():
                    st.warning(
                        "Completa la categoría y el requisito."
                    )

                elif requiere_fecha and not nombre_fecha.strip():
                    st.warning("Indica el nombre de la fecha.")

                elif any(
                    normalizar_texto(r["requisito"])
                    == normalizar_texto(requisito)
                    for r in requisitos
                ):
                    st.warning("El requisito ya existe.")

                else:

                    db.table(
                        "checklist_requisitos"
                    ).insert({
                        "categoria": categoria.upper(),
                        "requisito": requisito.upper(),
                        "requiere_fecha": requiere_fecha,
                        "nombre_campo_fecha": (
                            nombre_fecha.upper()
                            if requiere_fecha else None
                        ),
                        "activo": True,
                        "orden": int(orden)
                    }).execute()

                    st.rerun()

        except Exception:
            st.error(
                "No fue posible administrar los requisitos."
            )


elif modulo == "Mi contraseña":
    st.subheader("Cambiar mi contraseña")
    with st.form("cambiar_clave"):
        anterior = st.text_input("Contraseña actual", type="password")
        nueva = st.text_input("Nueva contraseña (mínimo 8 caracteres)", type="password")
        confirmar = st.text_input("Confirmar nueva contraseña", type="password")
        cambiar = st.form_submit_button("Cambiar contraseña")
    if cambiar:
        if len(nueva) < 8 or nueva != confirmar:
            st.warning("La contraseña debe tener al menos 8 caracteres y coincidir con la confirmación.")
        else:
            try:
                correo = db.auth.get_user().user.email
                db.auth.sign_in_with_password({"email": correo, "password": anterior})
                db.auth.update_user({"password": nueva})
                st.success("Contraseña actualizada.")
            except Exception:
                st.error("No se pudo cambiar la contraseña. Verifica la contraseña actual.")
