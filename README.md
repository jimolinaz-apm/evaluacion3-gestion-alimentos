# Evaluación N°3 - Gestión de Inventario de Alimentos

**Alumno:** TTE José Molina Zapata
**Curso:** Programación Avanzada - I CRIM Sistemas de Armas, Academia Politécnica Militar
**Profesor:** Dr. Carlos Santibáñez Rodríguez
**Fecha de entrega:** 26-11-2026

Sistema web (Streamlit + Supabase) para gestionar los insumos de un casino: dado un menú y
una cantidad de comensales calcula ingredientes necesarios, costo por plato, merma física y en
pesos, y valor de venta (ganancia del 25 %).

## Perfiles
| Perfil | Qué ve |
|---|---|
| **COCINA** | Solo los ingredientes y cantidades a usar, y la cola de órdenes pendientes. Sin costos ni mermas. |
| **ADMIN** | Acceso total: panel con indicadores, tabla de órdenes con desglose, análisis de mermas, y también la vista Cocina. |

## Supuestos del cálculo (acordados con la pauta)
1. Los productos son **indivisibles**: se compran envases completos (`math.ceil`).
2. Los productos **no se guardan**: lo que sobra de un envase es merma.
3. Los envases se calculan solo con la columna *Utilidad* (comensales que cubre un envase). La receta indica qué ingredientes lleva. Ej.: cebolla = 1 por cada 2 personas.
4. **Costo por plato** = costo de todo lo comprado (merma incluida) / comensales.
5. **Precio de venta** = costo por plato × 1,25.

Ejemplo verificado: *Arroz con Pollo y Ensalada*, 12 comensales → costo total $21.400, merma $2.800,
costo por plato $1.783,33, precio de venta $2.229,17.

## Estructura
```
app/
  main.py        Punto de entrada y navegación por rol
  auth.py        Login con Supabase Auth y rol desde la tabla perfiles
  db.py          Consultas y guardado en Supabase
  calculo.py     Motor de cálculo (envases, costo, merma, precio)
  estructuras.py Clases (dataclasses): Ingrediente, LineaInsumo, ResultadoOrden
  tda.py         Cola de órdenes (TDA), ordenamiento por mezcla y búsqueda secuencial
  cocina.py      Interfaz del perfil Cocina
  admin.py       Panel gerencial del perfil Admin
  probar_calculo.py  Prueba del motor sin Streamlit ni Supabase
sql/
  esquema.sql    Tablas y seguridad (RLS)
  datos.sql      10 ingredientes, 10 recetas y sus ingredientes
  perfiles.sql   Asignación de roles a los usuarios
```

## Cómo ejecutarlo
1. Instalar dependencias: `pip install -r requirements.txt`
2. En Supabase (SQL Editor) ejecutar, en orden: `sql/esquema.sql`, `sql/datos.sql`.
3. En Supabase > Authentication crear dos usuarios (cocina y admin) y ejecutar `sql/perfiles.sql`.
4. Crear `.streamlit/secrets.toml` copiando `.streamlit/secrets.toml.example` y poniendo la URL y la clave del proyecto (este archivo **no** se sube a GitHub).
5. Ejecutar: `streamlit run app/main.py`
6. Probar solo el cálculo: `python app/probar_calculo.py`

## Estructuras y algoritmos usados
- **Clases** (`@dataclass`) para modelar los datos.
- **Cola (FIFO)** para las órdenes pendientes de preparación (`tda.py`).
- **Ordenamiento por mezcla** hecho a mano para rankear menús e ingredientes por pérdida de merma.
- **Búsqueda secuencial** para ubicar el perfil del usuario al iniciar sesión.