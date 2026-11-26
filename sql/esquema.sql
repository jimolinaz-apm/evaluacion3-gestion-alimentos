-- =====================================================================
-- Evaluación N°3 - Programación Avanzada (I CRIM Sistemas de Armas)
-- Esquema de base de datos en Supabase (PostgreSQL)
-- Se puede ejecutar más de una vez: no borra nada ("if not exists").
-- =====================================================================

-- ---------- CATÁLOGO: ingredientes ----------
-- "personas_por_envase" es la columna Utilidad de la pauta: cuántos comensales
-- cubre UN envase completo. Con ella se calculan envases y merma.
create table if not exists public.ingredientes (
  id bigint generated always as identity primary key,
  nombre text not null unique,
  costo_envase numeric(10,2) not null check (costo_envase > 0),
  unidad_compra text not null,                         -- unidad, paquete, kg, litro, empaque
  personas_por_envase integer not null check (personas_por_envase > 0)
);

-- ---------- CATÁLOGO: recetas ----------
create table if not exists public.recetas (
  id bigint generated always as identity primary key,
  nombre text not null unique,
  base_comensales integer not null default 4 check (base_comensales > 0)
);

-- Qué ingredientes lleva cada receta (relación N:M). "cantidad_base" guarda lo que
-- dice la pauta para la base de 4 comensales (referencia / documentación).
create table if not exists public.receta_ingredientes (
  receta_id bigint not null references public.recetas(id) on delete cascade,
  ingrediente_id bigint not null references public.ingredientes(id),
  cantidad_base numeric(6,2) not null check (cantidad_base > 0),
  unidad_receta text not null,                         -- 'unidades' o 'porciones'
  primary key (receta_id, ingrediente_id)
);

-- ---------- PERFILES (roles) ----------
-- Une un usuario de Supabase Auth con su rol: COCINA o ADMIN.
create table if not exists public.perfiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text,
  rol text not null check (rol in ('COCINA', 'ADMIN'))
);

-- ---------- ÓRDENES de servicio ----------
-- Una fila por servicio solicitado, con sus resultados ya calculados.
create table if not exists public.ordenes (
  id bigint generated always as identity primary key,
  receta_id bigint not null references public.recetas(id),
  comensales integer not null check (comensales > 0),
  costo_total numeric(12,2) not null,          -- todo lo comprado (envases completos)
  costo_por_plato numeric(12,2) not null,      -- costo_total / comensales
  merma_total numeric(12,2) not null,          -- pérdida en pesos por lo no utilizado
  precio_venta_plato numeric(12,2) not null,   -- costo_por_plato * 1.25
  ingreso_total numeric(12,2) not null,        -- precio_venta_plato * comensales
  creado_por text,                             -- correo del usuario que la registró
  created_at timestamptz not null default now()
);

-- Detalle de insumos de cada orden (envases, merma física y en pesos).
create table if not exists public.orden_detalle (
  id bigint generated always as identity primary key,
  orden_id bigint not null references public.ordenes(id) on delete cascade,
  ingrediente_id bigint not null references public.ingredientes(id),
  envases integer not null check (envases > 0),
  costo_compra numeric(12,2) not null,
  merma_envases numeric(8,3) not null check (merma_envases >= 0),   -- fracción de envase sobrante
  merma_costo numeric(12,2) not null check (merma_costo >= 0)
);

-- ---------- SEGURIDAD (RLS) ----------
-- RLS activado y SIN políticas públicas: la clave publishable/anon no puede leer
-- ni escribir nada. La app accede desde el servidor con la clave guardada en
-- st.secrets (nunca en el repositorio).
alter table public.ingredientes enable row level security;
alter table public.recetas enable row level security;
alter table public.receta_ingredientes enable row level security;
alter table public.perfiles enable row level security;
alter table public.ordenes enable row level security;
alter table public.orden_detalle enable row level security;

notify pgrst, 'reload schema';