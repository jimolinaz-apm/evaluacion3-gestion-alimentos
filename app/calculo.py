"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: calculo.py - Motor de cálculo y gestión de mermas (Actividad 2)
Librerías: math (biblioteca estándar)

Este módulo NO usa Streamlit ni Supabase: solo hace matemática. Separar la lógica
de cálculo de la interfaz y de la base de datos permite probarla de forma
independiente (ver probar_calculo.py) y reutilizarla en las vistas Cocina y Admin.

SUPUESTOS ACORDADOS (ver pauta):
  1. Los productos son INDIVISIBLES: no se compran fracciones de envase.
  2. Los productos NO se pueden guardar: lo que sobra de un envase abierto es merma.
  3. La cantidad de envases se calcula solo con la columna "Utilidad" de la tabla
     (personas que cubre un envase). La receta indica QUÉ ingredientes lleva.
     Ejemplo: la cebolla rinde 2 personas por unidad, aunque la receta diga "1 unidad".
  4. Costo por plato = costo de TODO lo comprado (merma incluida) / comensales.
  5. Precio de venta = costo por plato * 1,25 (ganancia del 25% sobre el costo).
"""
import math

from estructuras import Ingrediente, LineaInsumo, ResultadoOrden

MARGEN_GANANCIA = 0.25   # 25% de ganancia sobre el costo (supuesto 5)


def validar_comensales(comensales):
    """Valida la cantidad de comensales; si no es válida lanza ValueError.

    Se rechaza: valores nulos, no enteros, booleanos (True == 1 en Python, pero no
    es una cantidad), cero y negativos. Se usa tanto en el motor como en el formulario.
    """
    if comensales is None:
        raise ValueError("Debe ingresar la cantidad de comensales.")
    if isinstance(comensales, bool) or not isinstance(comensales, int):
        raise ValueError("La cantidad de comensales debe ser un número entero.")
    if comensales <= 0:
        raise ValueError("La cantidad de comensales debe ser mayor que cero.")


def calcular_insumo(ingrediente: Ingrediente, comensales: int) -> LineaInsumo:
    """Calcula envases, costo y merma de UN ingrediente para N comensales."""
    # Envases completos: se redondea HACIA ARRIBA porque el producto es indivisible.
    # Ej.: 12 comensales / 10 por paquete = 1,2 -> hay que abrir 2 paquetes.
    envases = math.ceil(comensales / ingrediente.personas_por_envase)

    costo_compra = envases * ingrediente.costo_envase

    # Merma física: lo que sobra de lo comprado. Se calcula con ENTEROS (personas) y
    # recién al final se divide, para no arrastrar errores de decimales de los float.
    #   personas cubiertas por lo comprado - personas que realmente comen
    sobrante_personas = envases * ingrediente.personas_por_envase - comensales
    merma_envases = sobrante_personas / ingrediente.personas_por_envase   # fracción de envase

    # Pérdida en pesos: fracción sobrante * precio del envase.
    merma_costo = merma_envases * ingrediente.costo_envase

    return LineaInsumo(
        ingrediente=ingrediente,
        envases=envases,
        costo_compra=round(costo_compra, 2),
        merma_envases=round(merma_envases, 3),
        merma_costo=round(merma_costo, 2),
    )


def calcular_orden(ingredientes: list, comensales: int) -> ResultadoOrden:
    """Calcula un servicio completo: recibe los ingredientes de la receta y los comensales."""
    validar_comensales(comensales)
    if not ingredientes:
        raise ValueError("La receta no tiene ingredientes.")

    # Un cálculo por ingrediente (recorrido secuencial de la lista).
    lineas = [calcular_insumo(ing, comensales) for ing in ingredientes]

    costo_total = sum(l.costo_compra for l in lineas)
    merma_total = sum(l.merma_costo for l in lineas)

    # Costo por plato: total comprado (productos indivisibles) dividido en los comensales.
    costo_por_plato = costo_total / comensales

    # Precio de venta con 25% de ganancia. Se calcula desde el valor SIN redondear
    # para no acumular error; se redondea recién al mostrar/guardar.
    precio_venta_plato = costo_por_plato * (1 + MARGEN_GANANCIA)

    # Ingreso proyectado de todo el servicio (se calcula desde el total, no desde el
    # precio redondeado, para que no aparezcan diferencias de centavos).
    ingreso_total = costo_total * (1 + MARGEN_GANANCIA)

    return ResultadoOrden(
        comensales=comensales,
        lineas=lineas,
        costo_total=round(costo_total, 2),
        costo_por_plato=round(costo_por_plato, 2),
        merma_total=round(merma_total, 2),
        precio_venta_plato=round(precio_venta_plato, 2),
        ingreso_total=round(ingreso_total, 2),
    )