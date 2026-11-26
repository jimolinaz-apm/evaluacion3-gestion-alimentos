"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: auth.py - Inicio de sesión y control de acceso por rol (Actividad 3)
Librerías: streamlit

FLUJO: 1) Supabase Auth valida correo y contraseña. 2) Se busca el correo en la
tabla 'perfiles' para saber el ROL (COCINA o ADMIN). 3) En session_state se guarda
SOLO correo y rol; la contraseña y la sesión de Supabase no se conservan.
"""
import streamlit as st

import db
from tda import buscar_secuencial

ROLES_VALIDOS = ("COCINA", "ADMIN")


def usuario_actual():
    """Devuelve (correo, rol) del usuario con sesión, o None si no ha iniciado."""
    if "rol" in st.session_state and "correo" in st.session_state:
        return st.session_state["correo"], st.session_state["rol"]
    return None


def mostrar_login():
    """Dibuja el formulario de ingreso y, si las credenciales son correctas,
    guarda el rol en la sesión y recarga la página."""
    st.title("🍽️ Gestión de Inventario de Alimentos")
    st.caption("Ingrese con su cuenta institucional.")

    with st.form("form_login"):
        correo = st.text_input("Correo")
        clave = st.text_input("Contraseña", type="password")
        enviar = st.form_submit_button("Ingresar")

    if not enviar:
        return

    # Validación de campos vacíos antes de consultar a Supabase.
    if not correo.strip() or not clave:
        st.error("Debe ingresar correo y contraseña.")
        return

    try:
        # Cliente NUEVO en cada intento: la sesión de Supabase queda solo ahí.
        respuesta = db.nuevo_cliente().auth.sign_in_with_password(
            {"email": correo.strip().lower(), "password": clave})
        user_id = respuesta.user.id
    except Exception:
        # Mensaje genérico: no se dice si falló el correo o la clave.
        st.error("Correo o contraseña incorrectos.")
        return

    # Búsqueda SECUENCIAL del perfil del usuario en la tabla de perfiles.
    perfil = buscar_secuencial(db.cargar_perfiles(), lambda p: p["id"] == user_id)
    if perfil is None or perfil["rol"] not in ROLES_VALIDOS:
        st.error("Su usuario no tiene un rol asignado. Contacte al administrador.")
        return

    st.session_state["correo"] = perfil["email"]
    st.session_state["rol"] = perfil["rol"]
    st.rerun()


def cerrar_sesion():
    """Borra los datos de la sesión (incluida la cola de órdenes) y vuelve al login."""
    st.session_state.clear()
    st.rerun()