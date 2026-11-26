"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: cocina.py - Interfaz del perfil COCINA (Actividad 3)
Librerías: streamlit

REGLA DE NEGOCIO: el perfil Cocina ve SOLO los ingredientes y cantidades a usar.
El sistema igualmente calcula costos y mermas y los guarda en Supabase para el
administrador, pero esos valores NUNCA se muestran en esta pantalla.
"""
import streamlit as st

import db
from calculo import calcular_orden, validar_comensales
from tda import ColaOrdenes


def _cola():
    """Obtiene la cola de órdenes pendientes de esta sesión (la crea si no existe)."""
    if "cola" not in st.session_state:
        st.session_state["cola"] = ColaOrdenes()
    return st.session_state["cola"]


def _mostrar_orden(orden):
    """Muestra una orden: menú, comensales y SOLO ingredientes con sus cantidades."""
    st.markdown(f"**Orden N° {orden['id']} · {orden['menu']} · {orden['comensales']} comensales**")
    for nombre, envases, unidad in orden["insumos"]:
        st.write(f"- {nombre}: {envases} {unidad}")


def mostrar(correo):
    """Pantalla principal del perfil Cocina."""
    st.header("👨‍🍳 Cocina: nueva orden de preparación")

    recetas = db.cargar_recetas()
    if not recetas:
        st.warning("No hay menús cargados en la base de datos.")
        return
    nombres = [r["nombre"] for r in recetas]

    # Formulario: nada se calcula hasta presionar el botón.
    with st.form("form_orden"):
        menu = st.selectbox("Tipo de menú", nombres)
        # value=None deja el campo vacío al inicio: así se puede detectar "nulo".
        comensales = st.number_input("Cantidad de comensales", value=None, step=1,
                                     format="%d", placeholder="Ej.: 12")
        enviar = st.form_submit_button("Calcular y enviar a preparación")

    if enviar:
        try:
            # El campo viene como int o None; la validación rechaza nulo, 0 y negativos.
            if comensales is not None:
                comensales = int(comensales)
            validar_comensales(comensales)

            receta = recetas[nombres.index(menu)]
            pares = db.cargar_ingredientes_receta(receta["id"])        # [(id, Ingrediente)]
            resultado = calcular_orden([ing for _, ing in pares], comensales)
            orden_id = db.guardar_orden(receta["id"], resultado,
                                        [i for i, _ in pares], correo)
        except ValueError as e:
            st.error(str(e))                    # error de validación: mensaje claro
        except Exception:
            st.error("No se pudo guardar la orden. Intente nuevamente.")
        else:
            # Se encola SOLO lo que Cocina puede ver (sin costos ni mermas).
            _cola().encolar({
                "id": orden_id, "menu": menu, "comensales": comensales,
                "insumos": [(l.ingrediente.nombre, l.envases, l.ingrediente.unidad_compra)
                            for l in resultado.lineas],
            })
            st.success(f"Orden N° {orden_id} registrada.")

    # ---- Cola de preparación (FIFO) ----
    st.divider()
    cola = _cola()
    st.subheader(f"Órdenes pendientes de preparación ({cola.tamano()})")
    if cola.esta_vacia():
        st.info("No hay órdenes pendientes.")
        return

    st.caption("Se preparan en orden de llegada: primero la que está arriba.")
    _mostrar_orden(cola.ver_frente())
    if st.button("✅ Marcar como preparada"):
        cola.desencolar()
        st.rerun()
    resto = cola.a_lista()[1:]
    if resto:
        with st.expander(f"Siguientes en la cola ({len(resto)})"):
            for orden in resto:
                _mostrar_orden(orden)