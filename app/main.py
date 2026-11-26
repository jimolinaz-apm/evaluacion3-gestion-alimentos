"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: main.py - Punto de entrada. Navegación según el rol.
Ejecutar con:  streamlit run app/main.py
Librerías: streamlit

ROLES:
  COCINA -> solo la pantalla de Cocina (cantidades de insumos, sin costos).
  ADMIN  -> acceso total: Panel de administración y también la vista Cocina.
"""
import streamlit as st

import auth
import cocina

st.set_page_config(page_title="Gestión de Alimentos", page_icon="🍽️", layout="wide")

usuario = auth.usuario_actual()

# Sin sesión iniciada: se muestra el login y se DETIENE el resto de la página.
if usuario is None:
    auth.mostrar_login()
    st.stop()

correo, rol = usuario

# Barra lateral: quién está conectado y botón para salir.
st.sidebar.write(f"👤 {correo}")
st.sidebar.write(f"Rol: **{rol}**")
if st.sidebar.button("Cerrar sesión"):
    auth.cerrar_sesion()

if rol == "ADMIN":
    # El módulo del panel se importa solo si el rol corresponde (mínimo privilegio).
    import admin
    pestana_admin, pestana_cocina = st.tabs(["📊 Panel de administración", "👨‍🍳 Cocina"])
    with pestana_admin:
        admin.mostrar()
    with pestana_cocina:
        cocina.mostrar(correo)
else:
    cocina.mostrar(correo)