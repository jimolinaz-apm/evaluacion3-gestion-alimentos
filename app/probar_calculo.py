"""
Evaluación N°3 - Programación Avanzada
Alumno: TTE José Molina Zapata
Módulo: probar_calculo.py - Prueba del motor de cálculo SIN Streamlit ni Supabase.
Ejecutar con:  python app/probar_calculo.py
"""
from calculo import calcular_orden, validar_comensales
from estructuras import Ingrediente

# Ingredientes del menú "Arroz con Pollo y Ensalada" (datos de la pauta)
pollo = Ingrediente("Tuto de pollo", 1200, "unidad", 1)
arroz = Ingrediente("Arroz", 1500, "paquete", 10)
lechuga = Ingrediente("Lechuga", 1000, "unidad", 10)
aceite = Ingrediente("Aceite", 1000, "litro", 10)

r = calcular_orden([pollo, arroz, lechuga, aceite], 12)

print("Arroz con Pollo y Ensalada - 12 comensales")
for l in r.lineas:
    print(f"  {l.ingrediente.nombre:14s} envases={l.envases:2d}  costo=${l.costo_compra:>9,.2f}  "
          f"merma={l.merma_envases} {l.ingrediente.unidad_compra} = ${l.merma_costo:,.2f}")
print(f"Costo total        ${r.costo_total:,.2f}")
print(f"Merma total        ${r.merma_total:,.2f}")
print(f"Costo por plato    ${r.costo_por_plato:,.2f}")
print(f"Precio de venta    ${r.precio_venta_plato:,.2f}")
print(f"Ingreso proyectado ${r.ingreso_total:,.2f}")

# Valores esperados (calculados a mano)
assert r.costo_total == 21400 and r.merma_total == 2800
assert r.costo_por_plato == 1783.33 and r.precio_venta_plato == 2229.17
assert r.ingreso_total == 26750
print("\nPrueba principal: OK")

# Validaciones: todos estos valores deben ser rechazados
for malo in (0, -3, None, 2.5, True, "12"):
    try:
        validar_comensales(malo)
        print(f"ERROR: aceptó {malo!r}")
    except ValueError as e:
        print(f"Rechaza {malo!r:6}: {e}")