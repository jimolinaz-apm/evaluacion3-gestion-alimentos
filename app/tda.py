"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: tda.py - Estructuras de datos y algoritmos hechos a mano (IE1, IE4, IE5)
Librerías: ninguna (solo Python estándar)

Contiene:
  1. ColaOrdenes: TDA COLA (FIFO). Las órdenes de cocina se preparan en el orden
     en que llegaron: "el primero en entrar es el primero en salir".
  2. ordenar_mezcla: ordenamiento INTERNO por mezcla (merge sort), escrito a mano,
     para jerarquizar menús/insumos por pérdida de merma.
  3. buscar_secuencial: búsqueda SECUENCIAL (recorre uno a uno hasta encontrar).

DECISIÓN DE DISEÑO: no se usan sorted() ni deque porque la pauta evalúa
que se comprenda y se implemente la estructura/algoritmo.
"""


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