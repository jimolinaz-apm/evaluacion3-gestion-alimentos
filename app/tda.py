"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: tda.py - Estructuras de datos y algoritmos hechos a mano (IE1, IE4, IE5)
Librerías: json, os, tempfile (biblioteca estándar)

Contiene:
  1. ColaOrdenes: TDA COLA (FIFO). Las órdenes de cocina se preparan en el orden
     en que llegaron: "el primero en entrar es el primero en salir".
  2. ordenar_mezcla: ordenamiento INTERNO por mezcla (merge sort), escrito a mano,
     para jerarquizar menús/insumos por pérdida de merma.
  3. ordenar_externo: ordenamiento EXTERNO (por bloques en archivos temporales),
     para cuando los datos no caben en memoria. Usa ordenar_mezcla por dentro.
  4. buscar_secuencial: búsqueda SECUENCIAL (recorre uno a uno hasta encontrar).

DECISIÓN DE DISEÑO: no se usan sorted() ni deque porque la pauta evalúa
que se comprenda y se implemente la estructura/algoritmo.
"""

import json
import os
import tempfile


class ColaOrdenes:
    """TDA Cola (FIFO) de órdenes pendientes de preparación.

    Operaciones: encolar (agrega al final), desencolar (saca del frente),
    ver_frente, esta_vacia, tamano y a_lista.
    Se guarda en una lista y un índice 'inicio' que marca el frente; así
    desencolar no tiene que desplazar todos los elementos.
    """

    def __init__(self):
        self._datos = []     # elementos guardados
        self._inicio = 0     # posición del elemento que está al frente

    def encolar(self, orden):
        """Agrega una orden al FINAL de la cola."""
        self._datos.append(orden)

    def desencolar(self):
        """Saca y devuelve la orden del FRENTE. Error si la cola está vacía."""
        if self.esta_vacia():
            raise IndexError("No hay órdenes pendientes.")
        orden = self._datos[self._inicio]
        self._inicio += 1
        # Cuando ya se sacó todo, se reinicia la lista para no acumular basura.
        if self._inicio == len(self._datos):
            self._datos = []
            self._inicio = 0
        return orden

    def ver_frente(self):
        """Devuelve la próxima orden sin sacarla (None si no hay)."""
        return None if self.esta_vacia() else self._datos[self._inicio]

    def esta_vacia(self):
        return self._inicio >= len(self._datos)

    def tamano(self):
        return len(self._datos) - self._inicio

    def a_lista(self):
        """Copia de las órdenes pendientes, de la más antigua a la más nueva."""
        return self._datos[self._inicio:]


def ordenar_mezcla(elementos, clave, descendente=False):
    """Ordenamiento por mezcla (merge sort). Devuelve una lista NUEVA ordenada.

    elementos : lista de cualquier cosa (diccionarios, objetos, ...)
    clave     : función que entrega el valor por el cual se ordena
    descendente: True para ordenar de mayor a menor (ej.: mayor merma primero)

    Idea: dividir la lista en dos mitades, ordenar cada una (recursivamente) y
    mezclarlas eligiendo siempre el menor de los dos frentes. Es ESTABLE: si dos
    elementos empatan, conserva su orden original. Costo: O(n log n).
    """
    if len(elementos) <= 1:                  # caso base: ya está ordenada
        return list(elementos)

    medio = len(elementos) // 2
    izq = ordenar_mezcla(elementos[:medio], clave, descendente)
    der = ordenar_mezcla(elementos[medio:], clave, descendente)

    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        # 'va_primero' decide si el elemento izquierdo se pone antes que el derecho.
        if descendente:
            va_primero = clave(izq[i]) >= clave(der[j])
        else:
            va_primero = clave(izq[i]) <= clave(der[j])
        if va_primero:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])    # lo que quede en una de las mitades ya está ordenado
    resultado.extend(der[j:])
    return resultado


def buscar_secuencial(elementos, condicion):
    """Búsqueda secuencial: recorre de a uno y devuelve el PRIMERO que cumple.

    condicion: función que recibe un elemento y devuelve True/False.
    Devuelve None si ninguno cumple. Costo: O(n) (en el peor caso mira todos).
    """
    for elemento in elementos:
        if condicion(elemento):
            return elemento
    return None


def ordenar_externo(filas, clave, tamano_bloque=50, descendente=False):
    """Ordenamiento EXTERNO por mezcla de bloques (external merge sort).

    Se usa cuando hay más datos de los que caben en memoria. Funciona en dos fases:
      1) Se lee la entrada en BLOQUES de 'tamano_bloque' filas. Cada bloque se ordena
         en memoria (con ordenar_mezcla) y se guarda en un archivo temporal ("corrida").
      2) Se mezclan las corridas: en cada paso solo hay UNA fila de cada archivo en
         memoria; se toma la menor (o mayor) de todas y se avanza ese archivo.

    filas      : lista de diccionarios (deben poder guardarse como JSON)
    clave      : función que entrega el valor por el cual se ordena
    tamano_bloque: cuántas filas se ordenan juntas en memoria
    Devuelve la lista completa ordenada. Los archivos temporales se borran solos.
    """
    if tamano_bloque < 1:
        raise ValueError("El tamaño de bloque debe ser al menos 1.")

    with tempfile.TemporaryDirectory() as carpeta:
        # --- Fase 1: crear corridas ordenadas en disco ---
        rutas = []
        for inicio in range(0, len(filas), tamano_bloque):
            bloque = ordenar_mezcla(filas[inicio:inicio + tamano_bloque], clave, descendente)
            ruta = os.path.join(carpeta, f"corrida_{len(rutas)}.jsonl")
            with open(ruta, "w", encoding="utf-8") as f:
                for fila in bloque:
                    f.write(json.dumps(fila) + "\n")      # una fila por línea
            rutas.append(ruta)

        # --- Fase 2: mezclar las corridas leyendo una fila a la vez de cada una ---
        archivos = [open(r, "r", encoding="utf-8") for r in rutas]
        try:
            frentes = []                  # fila actual de cada archivo (None si se acabó)
            for a in archivos:
                linea = a.readline()
                frentes.append(json.loads(linea) if linea else None)

            resultado = []
            while True:
                elegido = None            # índice del archivo con la mejor fila
                for i, fila in enumerate(frentes):
                    if fila is None:
                        continue
                    if elegido is None:
                        elegido = i
                    else:
                        a_clave, b_clave = clave(fila), clave(frentes[elegido])
                        # '<' o '>' estricto: ante empate gana el archivo anterior (estable)
                        if (a_clave > b_clave) if descendente else (a_clave < b_clave):
                            elegido = i
                if elegido is None:       # todos los archivos terminaron
                    break
                resultado.append(frentes[elegido])
                linea = archivos[elegido].readline()
                frentes[elegido] = json.loads(linea) if linea else None
            return resultado
        finally:
            for a in archivos:            # cierra siempre los archivos, aunque haya error
                a.close()