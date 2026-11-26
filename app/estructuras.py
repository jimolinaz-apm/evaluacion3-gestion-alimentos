"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Curso: I CRIM Sistemas de Armas - Academia Politécnica Militar
Profesor: Dr. Carlos Santibáñez Rodríguez
Fecha: 26-11-2026
Módulo: estructuras.py - Clases (POO) que modelan los datos del sistema.
Librerías: dataclasses (biblioteca estándar)

DECISIÓN DE DISEÑO: se usan clases (@dataclass) en vez de diccionarios sueltos
porque cada objeto queda con campos con nombre y tipo conocidos, el código se lee
mejor y se evitan errores de escritura en las claves. "frozen=True" las hace
inmutables: un resultado ya calculado no se puede alterar por accidente.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Ingrediente:
    """Un producto del catálogo (equivale a una fila de la tabla 'ingredientes')."""
    nombre: str
    costo_envase: float          # precio de UN envase completo, en pesos
    unidad_compra: str           # unidad, paquete, kg, litro, empaque
    personas_por_envase: int     # columna "Utilidad": comensales que cubre un envase


@dataclass(frozen=True)
class LineaInsumo:
    """Resultado del cálculo para UN ingrediente dentro de una orden."""
    ingrediente: Ingrediente
    envases: int                 # envases completos que hay que usar (redondeo hacia arriba)
    costo_compra: float          # envases * costo_envase
    merma_envases: float         # fracción de envase que sobra (merma física)
    merma_costo: float           # valor en pesos de esa fracción (pérdida por merma)


@dataclass(frozen=True)
class ResultadoOrden:
    """Resultado completo de un servicio (una receta para N comensales)."""
    comensales: int
    lineas: list = field(default_factory=list)   # lista de LineaInsumo
    costo_total: float = 0.0          # todo lo comprado, con envases completos
    costo_por_plato: float = 0.0      # costo_total / comensales
    merma_total: float = 0.0          # pérdida total en pesos por lo no utilizado
    precio_venta_plato: float = 0.0   # costo_por_plato con 25% de ganancia
    ingreso_total: float = 0.0        # ingreso proyectado de todo el servicio