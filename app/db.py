"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: db.py - Acceso a Supabase (consultas y guardado). Actividad 1 y 3.
Librerías: streamlit, supabase

SEGURIDAD: la URL y la clave se leen de st.secrets (archivo .streamlit/secrets.toml
en tu computador, o "Secrets" en Streamlit Cloud). NUNCA van escritas en el código
ni se suben a GitHub. La clave de servidor se usa solo aquí, en el servidor.
"""
import streamlit as st
from supabase import create_client

from estructuras import Ingrediente


@st.cache_resource
def get_cliente():
    """Cliente de Supabase compartido (se crea una sola vez y se reutiliza)."""
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def nuevo_cliente():
    """Cliente NUEVO (no compartido). Se usa solo para el login: así la sesión de
    un usuario nunca se mezcla con la de otro."""
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def cargar_perfiles():
    """Lista de perfiles (id, email, rol) para validar usuarios y roles."""
    return get_cliente().table("perfiles").select("id, email, rol").execute().data


def cargar_recetas():
    """Menús disponibles, ordenados por nombre."""
    return (get_cliente().table("recetas").select("id, nombre")
            .order("nombre").execute().data)


def cargar_ingredientes_receta(receta_id):
    """Ingredientes de una receta. Devuelve lista de tuplas (ingrediente_id, Ingrediente).

    Usa la relación receta_ingredientes -> ingredientes de una sola consulta.
    """
    filas = (get_cliente().table("receta_ingredientes")
             .select("ingrediente_id, ingredientes(nombre, costo_envase, unidad_compra, personas_por_envase)")
             .eq("receta_id", receta_id).execute().data)
    resultado = []
    for f in filas:
        d = f["ingredientes"]
        resultado.append((f["ingrediente_id"], Ingrediente(
            nombre=d["nombre"],
            costo_envase=float(d["costo_envase"]),
            unidad_compra=d["unidad_compra"],
            personas_por_envase=int(d["personas_por_envase"]),
        )))
    return resultado


def guardar_orden(receta_id, resultado, ids_ingredientes, usuario):
    """Guarda la orden (cabecera) y su detalle (una fila por ingrediente).

    ids_ingredientes: lista de ids en el MISMO orden que resultado.lineas.
    Devuelve el id de la orden. Si falla el detalle, borra la cabecera para no
    dejar una orden "huérfana" sin detalle (compensación manual).
    """
    cli = get_cliente()
    cab = cli.table("ordenes").insert({
        "receta_id": receta_id,
        "comensales": resultado.comensales,
        "costo_total": resultado.costo_total,
        "costo_por_plato": resultado.costo_por_plato,
        "merma_total": resultado.merma_total,
        "precio_venta_plato": resultado.precio_venta_plato,
        "ingreso_total": resultado.ingreso_total,
        "creado_por": usuario,
    }).execute().data[0]
    orden_id = cab["id"]
    try:
        detalle = [{
            "orden_id": orden_id,
            "ingrediente_id": ing_id,
            "envases": l.envases,
            "costo_compra": l.costo_compra,
            "merma_envases": l.merma_envases,
            "merma_costo": l.merma_costo,
        } for ing_id, l in zip(ids_ingredientes, resultado.lineas)]
        cli.table("orden_detalle").insert(detalle).execute()
    except Exception:
        cli.table("ordenes").delete().eq("id", orden_id).execute()
        raise
    return orden_id


def cargar_ordenes():
    """Todas las órdenes con el nombre del menú (tabla 'recetas' unida por receta_id).
    Solo la usa el panel de administración."""
    return (get_cliente().table("ordenes")
            .select("id, comensales, costo_total, costo_por_plato, merma_total, "
                    "precio_venta_plato, ingreso_total, creado_por, created_at, recetas(nombre)")
            .order("id").execute().data)


def cargar_detalle():
    """Detalle por ingrediente de todas las órdenes (con nombre y unidad del insumo)."""
    return (get_cliente().table("orden_detalle")
            .select("orden_id, envases, costo_compra, merma_envases, merma_costo, "
                    "ingredientes(nombre, unidad_compra)")
            .order("id").execute().data)