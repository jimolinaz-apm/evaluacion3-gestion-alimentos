"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: admin.py - Panel gerencial del perfil ADMIN (Actividad 4)
Librerías: streamlit, pandas, matplotlib

CONTENIDO:
  1. KPIs: servicios, costo total, pérdida por merma, ingresos proyectados.
  2. Tabla de órdenes filtrable por menú, con desglose por ingrediente.
  3. Análisis de mermas: ranking de menús e ingredientes (tablas y gráficos).

Los rankings se ordenan con ordenar_mezcla (merge sort hecho a mano, ver tda.py).
Los datos ya vienen calculados desde Supabase: aquí solo se leen y se resumen.
"""
import matplotlib
matplotlib.use("Agg")                       # modo sin ventana: necesario en servidor
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import db
from tda import ordenar_externo, ordenar_mezcla

COLOR = "#1f6f8b"                           # un solo color: las barras comparan la misma medida


def clp(valor):
    """Formato de pesos chilenos: 21400 -> $21.400"""
    return "$" + f"{valor:,.0f}".replace(",", ".")


def num(valor):
    """Número con coma decimal y sin ceros sobrantes: 0.8 -> 0,8 ; 2.0 -> 2"""
    return f"{valor:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _cargar():
    """Lee órdenes y detalle de Supabase y los deja en tablas (DataFrame) limpias."""
    ordenes = pd.DataFrame(db.cargar_ordenes())
    detalle = pd.DataFrame(db.cargar_detalle())
    if ordenes.empty:
        return ordenes, detalle

    # 'recetas' viene anidado como {"nombre": ...}: se extrae el nombre del menú.
    ordenes["menu"] = ordenes["recetas"].apply(lambda r: r["nombre"])
    # Fecha en hora de Chile, legible.
    ordenes["fecha"] = (pd.to_datetime(ordenes["created_at"], utc=True)
                        .dt.tz_convert("America/Santiago").dt.strftime("%d-%m-%Y %H:%M"))
    for col in ("costo_total", "costo_por_plato", "merma_total",
                "precio_venta_plato", "ingreso_total"):
        ordenes[col] = pd.to_numeric(ordenes[col])

    if not detalle.empty:
        detalle["insumo"] = detalle["ingredientes"].apply(lambda i: i["nombre"])
        detalle["unidad"] = detalle["ingredientes"].apply(lambda i: i["unidad_compra"])
        for col in ("costo_compra", "merma_envases", "merma_costo"):
            detalle[col] = pd.to_numeric(detalle[col])
    return ordenes, detalle


def _agrupar(filas, campo_clave, campo_valor):
    """Suma 'campo_valor' por cada valor distinto de 'campo_clave'.
    Devuelve lista de dicts [{'nombre': ..., 'perdida': ...}] SIN ordenar."""
    totales = {}
    for fila in filas:
        totales[fila[campo_clave]] = totales.get(fila[campo_clave], 0) + fila[campo_valor]
    return [{"nombre": k, "perdida": round(v, 2)} for k, v in totales.items()]


def _grafico_barras(ranking, titulo):
    """Barras horizontales: la de mayor pérdida arriba."""
    nombres = [r["nombre"] for r in ranking][::-1]       # invertido: matplotlib dibuja de abajo hacia arriba
    valores = [r["perdida"] for r in ranking][::-1]
    fig, ax = plt.subplots(figsize=(7, max(2.5, 0.45 * len(nombres) + 1)))
    barras = ax.barh(nombres, valores, color=COLOR)
    ax.bar_label(barras, labels=[clp(v) for v in valores], padding=3, fontsize=9)
    ax.set_title(titulo, loc="left", fontsize=11)
    ax.set_xlabel("Pérdida por merma (pesos)")
    ax.set_xlim(0, max(valores) * 1.18 if max(valores) > 0 else 1)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    fig.tight_layout()
    return fig


def _kpis(ordenes):
    """Cuatro indicadores generales sobre las órdenes recibidas."""
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de servicios", f"{len(ordenes)}")
    c2.metric("Costo total acumulado", clp(ordenes["costo_total"].sum()))
    c3.metric("Pérdida total por merma", clp(ordenes["merma_total"].sum()))
    c4.metric("Ingresos proyectados", clp(ordenes["ingreso_total"].sum()))
    costo = ordenes["costo_total"].sum()
    if costo > 0:
        st.caption(f"La merma equivale al {num(100 * ordenes['merma_total'].sum() / costo)} % "
                   "de todo lo comprado.")


def _tabla_ordenes(ordenes, detalle):
    """Tabla filtrable por menú + orden elegido + desglose por ingrediente."""
    st.subheader("Órdenes")
    col1, col2 = st.columns(2)
    menus = ["Todos los menús"] + sorted(ordenes["menu"].unique())
    menu = col1.selectbox("Filtrar por tipo de menú", menus)
    criterio = col2.selectbox("Ordenar por", ["Más recientes primero", "Mayor pérdida por merma primero"])

    filtradas = ordenes if menu == menus[0] else ordenes[ordenes["menu"] == menu]
    if filtradas.empty:
        st.info("No hay órdenes para ese menú.")
        return

    # Merma física por orden: texto con lo que sobró de cada ingrediente, con su unidad
    # real (ej.: "Arroz 0,8 paquete · Lechuga 0,8 unidad"). Solo se listan los que sobran.
    textos = {}
    if not detalle.empty:
        for fila in detalle.to_dict("records"):
            if fila["merma_envases"] > 0:
                item = f"{fila['insumo']} {num(fila['merma_envases'])} {fila['unidad']}"
                textos.setdefault(fila["orden_id"], []).append(item)
    filtradas = filtradas.assign(
        merma_fisica=filtradas["id"].map(lambda i: " · ".join(textos.get(i, [])) or "Sin merma"),
        pct_merma=(100 * filtradas["merma_total"] / filtradas["costo_total"]).round(1))

    # Orden de las filas con el merge sort propio (sobre una lista de diccionarios).
    filas = filtradas.to_dict("records")
    if criterio.startswith("Mayor"):
        filas = ordenar_mezcla(filas, clave=lambda f: f["merma_total"], descendente=True)
    else:
        filas = ordenar_mezcla(filas, clave=lambda f: f["id"], descendente=True)

    tabla = pd.DataFrame(filas)[["id", "fecha", "menu", "comensales", "costo_por_plato",
                                  "merma_fisica", "merma_total", "pct_merma", "precio_venta_plato"]]
    tabla.columns = ["N° orden", "Fecha", "Menú", "Comensales", "Costo por plato ($)",
                     "Merma física (sobrante)", "Pérdida por merma ($)", "Merma (% del costo)",
                     "Valor de venta por plato ($)"]
    st.dataframe(tabla, hide_index=True,
                 column_config={
                     "Costo por plato ($)": st.column_config.NumberColumn(format="%.2f"),
                     "Pérdida por merma ($)": st.column_config.NumberColumn(format="%.2f"),
                     "Valor de venta por plato ($)": st.column_config.NumberColumn(format="%.2f"),
                     "Merma (% del costo)": st.column_config.NumberColumn(format="%.1f %%"),
                 })

    # Desglose por ingrediente de UNA orden.
    st.markdown("**Desglose de una orden por ingrediente**")
    numeros = [f["id"] for f in filas]
    elegida = st.selectbox("N° de orden", numeros, key="orden_desglose")
    if detalle.empty:
        return
    d = detalle[detalle["orden_id"] == elegida].copy()
    d["usados"] = d.apply(lambda f: f"{f['envases']} {f['unidad']}", axis=1)
    d["sobrante"] = d.apply(lambda f: f"{num(f['merma_envases'])} {f['unidad']}", axis=1)
    d = d[["insumo", "usados", "costo_compra", "sobrante", "merma_costo"]]
    d.columns = ["Ingrediente", "Cantidad comprada", "Costo compra ($)",
                 "Merma física (sobrante)", "Pérdida por merma ($)"]
    st.dataframe(d, hide_index=True)


def _analisis_mermas(ordenes, detalle):
    """Rankings de pérdida por menú y por ingrediente (tablas y gráficos)."""
    st.subheader("Análisis de mermas")
    if detalle.empty:
        st.info("Aún no hay detalle de órdenes.")
        return

    # Ranking de menús: de la mayor pérdida a la menor.
    menus = ordenar_mezcla(_agrupar(ordenes.to_dict("records"), "menu", "merma_total"),
                           clave=lambda r: r["perdida"], descendente=True)
    # Ranking de ingredientes.
    insumos = ordenar_mezcla(_agrupar(detalle.to_dict("records"), "insumo", "merma_costo"),
                             clave=lambda r: r["perdida"], descendente=True)

    st.markdown(f"Menú con **mayor** merma: **{menus[0]['nombre']}** ({clp(menus[0]['perdida'])}). "
                f"Ingrediente con mayor merma: **{insumos[0]['nombre']}** ({clp(insumos[0]['perdida'])}).")

    izq, der = st.columns(2)
    with izq:
        st.pyplot(_grafico_barras(menus, "Pérdida por merma según menú"))
        st.dataframe(pd.DataFrame(menus).rename(columns={"nombre": "Menú", "perdida": "Pérdida ($)"}),
                     hide_index=True)
    with der:
        st.pyplot(_grafico_barras(insumos, "Pérdida por merma según ingrediente"))
        # Merma física acumulada de cada ingrediente, en su unidad (kg, litros, paquetes...).
        fisica = {}
        unidad = {}
        for fila in detalle.to_dict("records"):
            fisica[fila["insumo"]] = fisica.get(fila["insumo"], 0) + fila["merma_envases"]
            unidad[fila["insumo"]] = fila["unidad"]
        for r in insumos:
            r["sobrante"] = f"{num(fisica[r['nombre']])} {unidad[r['nombre']]}"
        tabla_i = pd.DataFrame(insumos)[["nombre", "sobrante", "perdida"]]
        tabla_i.columns = ["Ingrediente", "Merma física acumulada", "Pérdida ($)"]
        st.dataframe(tabla_i, hide_index=True)
    plt.close("all")                         # libera la memoria de las figuras

    # Ordenamiento EXTERNO: ordena todo el historial por pérdida usando bloques en
    # archivos temporales (sirve aunque el historial crezca mucho).
    with st.expander("Órdenes con mayor pérdida por merma (ordenamiento externo)"):
        filas = [{"id": int(f["id"]), "menu": str(f["menu"]), "comensales": int(f["comensales"]),
                  "costo_total": float(f["costo_total"]), "merma_total": float(f["merma_total"])}
                 for f in ordenes.to_dict("records")]
        top = ordenar_externo(filas, clave=lambda f: f["merma_total"], tamano_bloque=50,
                              descendente=True)[:10]
        tabla = pd.DataFrame(top)
        tabla.columns = ["N° orden", "Menú", "Comensales", "Costo total ($)", "Pérdida por merma ($)"]
        st.dataframe(tabla, hide_index=True)


def mostrar():
    """Pantalla principal del perfil ADMIN."""
    st.header("📊 Panel de administración")
    ordenes, detalle = _cargar()
    if ordenes.empty:
        st.info("Aún no hay órdenes registradas. Cuando Cocina envíe la primera aparecerá aquí.")
        return

    _kpis(ordenes)
    tab1, tab2 = st.tabs(["Órdenes y desglose", "Análisis de mermas"])
    with tab1:
        _tabla_ordenes(ordenes, detalle)
    with tab2:
        _analisis_mermas(ordenes, detalle)