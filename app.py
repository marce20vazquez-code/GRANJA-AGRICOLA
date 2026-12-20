import streamlit as st
import pandas as pd
from datetime import date, timedelta

# Configuración de la página
st.set_page_config(
    page_title="Gestión Granja Avícola (100-300 Pollos)",
    page_icon="🐔",
    layout="wide"
)

# Inicializar estado en memoria para la bitácora y gastos
if "bitacora" not in st.session_state:
    st.session_state.bitacora = pd.DataFrame(
        columns=["Fecha", "Día del Ciclo", "Mortalidad", "Alimento (kg)", "Temp (°C)", "Notas"]
    )

if "gastos" not in st.session_state:
    st.session_state.gastos = pd.DataFrame([
        {"Concepto": "Adecuación de caseta", "Presupuesto_Est": 10000.0, "Gasto_Real": 0.0, "Tipo": "Inversión Fija"},
        {"Concepto": "Equipamiento avícola", "Presupuesto_Est": 5500.0, "Gasto_Real": 0.0, "Tipo": "Inversión Fija"},
        {"Concepto": "Pollito de 1 día", "Presupuesto_Est": 4800.0, "Gasto_Real": 0.0, "Tipo": "Operativo"},
        {"Concepto": "Alimento balanceado", "Presupuesto_Est": 9300.0, "Gasto_Real": 0.0, "Tipo": "Operativo"},
        {"Concepto": "Sanidad, cama y energía", "Presupuesto_Est": 1800.0, "Gasto_Real": 0.0, "Tipo": "Operativo"},
    ])

# Barra lateral para configuración del lote actual
st.sidebar.header("⚙️ Configuración del Lote")
cantidad_inicial = st.sidebar.slider("Tamaño del lote (pollos)", min_value=100, max_value=300, value=300, step=10)
fecha_inicio = st.sidebar.date_input("Fecha de llegada (Día 1)", value=date.today())
linea_genetica = st.sidebar.selectbox("Línea genética", ["Ross 308", "Cobb 500", "Otra"])

# Cálculos automáticos basados en la guía técnica
dias_transcurridos = (date.today() - fecha_inicio).days + 1
if dias_transcurridos < 1:
    dias_transcurridos = 0

mortalidad_total = int(st.session_state.bitacora["Mortalidad"].sum()) if not st.session_state.bitacora.empty else 0
aves_vivas = max(0, cantidad_inicial - mortalidad_total)

# Requerimientos estimados
alimento_total_kg = cantidad_inicial * 4.3
bultos_40kg = round(alimento_total_kg / 40, 1)
comederos_req = max(1, round(cantidad_inicial / 35))
bebederos_req = max(1, round(cantidad_inicial / 40))

# Encabezado principal
st.title("🐔 Administrador de Granja Avícola de Engorda")
st.caption(f"Modelo de traspatio tecnificado (100 - 300 aves) | Línea: **{linea_genetica}** | Ciclo: 42 a 49 días")

# Creación de pestañas
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Resumen y Lote",
    "💰 Presupuesto y Finanzas",
    "📅 Manejo por Etapa",
    "📋 Bitácora y Vacío Sanitario"
])

# ---------------------------------------------------------
# PESTAÑA 1: RESUMEN Y LOTE
# ---------------------------------------------------------
with tab1:
    st.subheader("Indicadores Clave del Ciclo Actual")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Aves Vivas", f"{aves_vivas} aves", f"-{mortalidad_total} bajas")
    col2.metric("Día del Ciclo", f"Día {dias_transcurridos}" if dias_transcurridos > 0 else "Por iniciar", "Meta: 42-49 días")
    col3.metric("Alimento Estimado", f"{alimento_total_kg:,.0f} kg", f"{bultos_40kg} bultos (40 kg)")
    col4.metric("Mortalidad %", f"{(mortalidad_total / cantidad_inicial) * 100:.2f}%")

    st.divider()
    st.subheader("Equipo y Espacio Recomendado")
    c1, c2, c3 = st.columns(3)
    c1.info(f"**Comederos de tolva:** {comederos_req} unidades\n\n(1 por cada 35 aves)")
    c2.info(f"**Bebederos de campana:** {bebederos_req} unidades\n\n(1 por cada 40 aves)")
    c3.info(f"**Caseta sugerida:** 25 a 30 m² (5m x 6m)\n\nDensidad ideal: 8 a 10 aves/m²")

    fecha_venta_min = fecha_inicio + timedelta(days=42)
    fecha_venta_max = fecha_inicio + timedelta(days=49)
    st.success(f"📅 **Ventana estimada de venta en pie (2.4 a 2.8 kg):** del **{fecha_venta_min.strftime('%d/%m/%Y')}** al **{fecha_venta_max.strftime('%d/%m/%Y')}**")

# ---------------------------------------------------------
# PESTAÑA 2: PRESUPUESTO Y FINANZAS
# ---------------------------------------------------------
with tab2:
    st.subheader("Control de Inversión y Gastos (MXN)")
    st.write("Edita la columna **Gasto_Real** directamente en la tabla para llevar tu control:")

    # Botón para cargar presupuesto sugerido según escala
    if st.button("Cargar presupuesto base estimado para 100 o 300 pollos"):
        if cantidad_inicial <= 150:
            est = [8000.0, 3250.0, 1900.0, 3800.0, 1250.0]
        else:
            est = [13000.0, 7000.0, 5700.0, 11400.0, 2500.0]
        st.session_state.gastos["Presupuesto_Est"] = est
        st.rerun()

    df_editado = st.data_editor(
        st.session_state.gastos,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Presupuesto_Est": st.column_config.NumberColumn("Presupuesto Est. ($)", format="$%.2f"),
            "Gasto_Real": st.column_config.NumberColumn("Gasto Real ($)", format="$%.2f"),
        }
    )
    st.session_state.gastos = df_editado

    total_est = df_editado["Presupuesto_Est"].sum()
    total_real = df_editado["Gasto_Real"].sum()
    total_operativo = df_editado[df_editado["Tipo"] == "Operativo"]["Gasto_Real"].sum()

    st.divider()
    st.subheader("Proyección de Ventas y Ganancia")
    p_col1, p_col2 = st.columns(2)
    with p_col1:
        peso_promedio = st.number_input("Peso promedio estimado en pie (kg)", min_value=1.5, max_value=4.0, value=2.6, step=0.1)
        precio_kg = st.number_input("Precio de venta por kg en pie ($ MXN)", min_value=20.0, max_value=120.0, value=55.0, step=1.0)

    ingreso_estimado = aves_vivas * peso_promedio * precio_kg
    ganancia_vs_total = ingreso_estimado - total_real
    ganancia_vs_operativo = ingreso_estimado - total_operativo

    with p_col2:
        st.metric("Total Invertido (Real)", f"${total_real:,.2f}", f"Presupuestado: ${total_est:,.2f}")
        st.metric("Ingreso Estimado por Venta", f"${ingreso_estimado:,.2f}")
        st.metric("Utilidad Neta (vs Gasto Total)", f"${ganancia_vs_total:,.2f}")
        if total_operativo > 0:
            st.caption(f"Utilidad solo descontando costos operativos del ciclo: **${ganancia_vs_operativo:,.2f}**")

# ---------------------------------------------------------
# PESTAÑA 3: MANEJO POR ETAPA
# ---------------------------------------------------------
with tab3:
    st.subheader("Protocolo Técnico por Etapa (Semanas 1 a 7)")
    etapas = pd.DataFrame([
        {
            "Semana": "Semana 1 (Días 1-7)",
            "Temperatura Objetivo": "32°C - 33°C",
            "Alimento": "Pre-iniciador / Iniciador (22-23% proteína)",
            "Actividades Críticas": "Recepción con agua templada y electrolitos; rodete cerrado; luz 23 h/día; revisión de buche lleno a las 24 h."
        },
        {
            "Semana": "Semana 2 (Días 8-14)",
            "Temperatura Objetivo": "29°C - 30°C",
            "Alimento": "Iniciador (21-22% proteína)",
            "Actividades Críticas": "Ampliación progresiva del rodete; vacunación Newcastle / Bronquitis en agua; equipo al nivel del dorso."
        },
        {
            "Semana": "Semanas 3-4 (Días 15-28)",
            "Temperatura Objetivo": "24°C - 27°C",
            "Alimento": "Crecimiento (19-20% proteína)",
            "Actividades Críticas": "Apertura total de la caseta; manejo activo de cortinas (arriba hacia abajo); retiro de criadoras según clima."
        },
        {
            "Semana": "Semanas 5-7 (Días 29-49)",
            "Temperatura Objetivo": "20°C - 23°C",
            "Alimento": "Finalizador (18% proteína)",
            "Actividades Críticas": "Prevención de estrés calórico; volteo de cama húmeda; ayuno de alimento 8 horas antes de la venta."
        }
    ])
    st.table(etapas)

    st.divider()
    st.subheader("✅ Checklist de Recepción y Bioseguridad")
    col_ch1, col_ch2 = st.columns(2)
    with col_ch1:
        st.checkbox("Cama seca de viruta de madera (8 a 10 cm de espesor)")
        st.checkbox("Rodete armado alrededor de criadoras")
        st.checkbox("Agua templada con electrolitos lista")
    with col_ch2:
        st.checkbox("Tapete sanitario en entrada con desinfectante")
        st.checkbox("Bodega de alimento cerrada y libre de humedad/roedores")
        st.checkbox("Cortinas laterales operando de arriba hacia abajo")

# ---------------------------------------------------------
# PESTAÑA 4: BITÁCORA Y VACÍO SANITARIO
# ---------------------------------------------------------
with tab4:
    st.subheader("Registro Diario del Lote")
    with st.form("form_registro"):
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        reg_fecha = f_col1.date_input("Fecha", value=date.today())
        reg_mortalidad = f_col2.number_input("Bajas / Mortalidad", min_value=0, step=1)
        reg_alimento = f_col3.number_input("Alimento servido (kg)", min_value=0.0, step=0.5)
        reg_temp = f_col4.number_input("Temp. caseta (°C)", min_value=0.0, max_value=50.0, value=28.0, step=0.5)
        reg_notas = st.text_input("Observaciones (ej. vacuna aplicada, volteo de cama, humedad)")

        enviado = st.form_submit_button("Agregar registro")
        if enviado:
            dia_calc = (reg_fecha - fecha_inicio).days + 1
            nuevo = pd.DataFrame([{
                "Fecha": reg_fecha.strftime("%Y-%m-%d"),
                "Día del Ciclo": dia_calc,
                "Mortalidad": reg_mortalidad,
                "Alimento (kg)": reg_alimento,
                "Temp (°C)": reg_temp,
                "Notas": reg_notas
            }])
            st.session_state.bitacora = pd.concat([st.session_state.bitacora, nuevo], ignore_index=True)
            st.success("Registro guardado en la bitácora.")
            st.rerun()

    st.dataframe(st.session_state.bitacora, use_container_width=True)

    # Descarga de bitácora en CSV
    if not st.session_state.bitacora.empty:
        csv = st.session_state.bitacora.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Descargar Bitácora en CSV",
            data=csv,
            file_name="bitacora_granja.csv",
            mime="text/csv"
        )

    st.divider()
    st.subheader("🧹 Vacío Sanitario Obligatorio (10 a 14 días)")
    st.warning("Al vender el lote completo, la caseta debe permanecer vacía, lavada a presión, encalada y desinfectada mínimo 10 a 14 días antes de recibir el siguiente lote.")
    fecha_fin_lote = st.date_input("Fecha de salida / venta del lote anterior", value=date.today() + timedelta(days=45))
    st.write(f"➡️ **Fecha mínima para recibir nuevo lote (10 días):** {(fecha_fin_lote + timedelta(days=10)).strftime('%d/%m/%Y')}")
    st.write(f"➡️ **Fecha óptima para recibir nuevo lote (14 días):** {(fecha_fin_lote + timedelta(days=14)).strftime('%d/%m/%Y')}")
