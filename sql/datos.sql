-- =====================================================================
-- Datos base de la pauta: 10 ingredientes y 10 recetas
-- Se puede ejecutar más de una vez (on conflict do nothing).
-- =====================================================================

-- Ingredientes: (nombre, costo del envase en $, unidad de compra, personas por envase)
insert into public.ingredientes (nombre, costo_envase, unidad_compra, personas_por_envase) values
  ('Cebolla',        500, 'unidad',  2),
  ('Arroz',         1500, 'paquete', 10),
  ('Tuto de pollo', 1200, 'unidad',  1),
  ('Carne molida',  1500, 'paquete', 4),
  ('Papa',          1000, 'kg',      4),
  ('Tomate',        1500, 'kg',      6),
  ('Fideos',        1200, 'paquete', 4),
  ('Lechuga',       1000, 'unidad',  10),
  ('Huevo',         4500, 'empaque', 12),
  ('Aceite',        1000, 'litro',   10)
on conflict (nombre) do nothing;

-- Recetas (todas con base de 4 comensales)
insert into public.recetas (nombre, base_comensales) values
  ('Arroz con Pollo y Ensalada', 4),
  ('Carne Molida con Papas y Arroz', 4),
  ('Tallarines con Salsa de Tomate', 4),
  ('Tortilla de Papas y Cebolla', 4),
  ('Pollo Salteado con Verduras', 4),
  ('Charquicán Simple', 4),
  ('Fideos con Huevo y Tomate', 4),
  ('Carne Molida con Arroz y Ensalada', 4),
  ('Papas Cocidas con Huevo y Lechuga', 4),
  ('Arroz Graneado con Huevo y Cebolla', 4)
on conflict (nombre) do nothing;

-- Ingredientes de cada receta, tal como los lista la pauta
-- (receta, ingrediente, cantidad base, unidad de la receta).
-- OJO: la pauta no lista arroz en "Carne Molida con Papas y Arroz"; se respeta tal cual.
insert into public.receta_ingredientes (receta_id, ingrediente_id, cantidad_base, unidad_receta)
select r.id, i.id, m.cantidad, m.unidad
from (values
  ('Arroz con Pollo y Ensalada',         'Tuto de pollo', 4, 'unidades'),
  ('Arroz con Pollo y Ensalada',         'Arroz',         4, 'porciones'),
  ('Arroz con Pollo y Ensalada',         'Lechuga',       1, 'unidades'),
  ('Arroz con Pollo y Ensalada',         'Aceite',        4, 'porciones'),

  ('Carne Molida con Papas y Arroz',     'Carne molida',  4, 'porciones'),
  ('Carne Molida con Papas y Arroz',     'Papa',          6, 'unidades'),
  ('Carne Molida con Papas y Arroz',     'Cebolla',       1, 'unidades'),
  ('Carne Molida con Papas y Arroz',     'Aceite',        4, 'porciones'),

  ('Tallarines con Salsa de Tomate',     'Fideos',        4, 'porciones'),
  ('Tallarines con Salsa de Tomate',     'Tomate',        4, 'unidades'),
  ('Tallarines con Salsa de Tomate',     'Cebolla',       1, 'unidades'),
  ('Tallarines con Salsa de Tomate',     'Aceite',        4, 'porciones'),

  ('Tortilla de Papas y Cebolla',        'Papa',          6, 'unidades'),
  ('Tortilla de Papas y Cebolla',        'Cebolla',       1, 'unidades'),
  ('Tortilla de Papas y Cebolla',        'Huevo',         6, 'unidades'),
  ('Tortilla de Papas y Cebolla',        'Aceite',        4, 'porciones'),

  ('Pollo Salteado con Verduras',        'Tuto de pollo', 4, 'unidades'),
  ('Pollo Salteado con Verduras',        'Tomate',        3, 'unidades'),
  ('Pollo Salteado con Verduras',        'Cebolla',       1, 'unidades'),
  ('Pollo Salteado con Verduras',        'Aceite',        4, 'porciones'),

  ('Charquicán Simple',                  'Papa',          6, 'unidades'),
  ('Charquicán Simple',                  'Lechuga',       1, 'unidades'),
  ('Charquicán Simple',                  'Cebolla',       1, 'unidades'),
  ('Charquicán Simple',                  'Aceite',        4, 'porciones'),

  ('Fideos con Huevo y Tomate',          'Fideos',        4, 'porciones'),
  ('Fideos con Huevo y Tomate',          'Huevo',         4, 'unidades'),
  ('Fideos con Huevo y Tomate',          'Tomate',        3, 'unidades'),
  ('Fideos con Huevo y Tomate',          'Aceite',        4, 'porciones'),

  ('Carne Molida con Arroz y Ensalada',  'Carne molida',  4, 'porciones'),
  ('Carne Molida con Arroz y Ensalada',  'Arroz',         4, 'porciones'),
  ('Carne Molida con Arroz y Ensalada',  'Lechuga',       1, 'unidades'),
  ('Carne Molida con Arroz y Ensalada',  'Tomate',        2, 'unidades'),

  ('Papas Cocidas con Huevo y Lechuga',  'Papa',          6, 'unidades'),
  ('Papas Cocidas con Huevo y Lechuga',  'Huevo',         4, 'unidades'),
  ('Papas Cocidas con Huevo y Lechuga',  'Lechuga',       1, 'unidades'),
  ('Papas Cocidas con Huevo y Lechuga',  'Aceite',        4, 'porciones'),

  ('Arroz Graneado con Huevo y Cebolla', 'Arroz',         4, 'porciones'),
  ('Arroz Graneado con Huevo y Cebolla', 'Huevo',         4, 'unidades'),
  ('Arroz Graneado con Huevo y Cebolla', 'Cebolla',       1, 'unidades'),
  ('Arroz Graneado con Huevo y Cebolla', 'Aceite',        4, 'porciones')
) as m(receta, ingrediente, cantidad, unidad)
join public.recetas r on r.nombre = m.receta
join public.ingredientes i on i.nombre = m.ingrediente
on conflict do nothing;

-- Verificación: debe dar 10 ingredientes, 10 recetas y 40 líneas de receta
select (select count(*) from public.ingredientes)        as ingredientes,
       (select count(*) from public.recetas)             as recetas,
       (select count(*) from public.receta_ingredientes) as lineas_receta;