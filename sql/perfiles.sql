-- Evaluación N°3 - Asigna el rol a cada usuario creado en Authentication.
insert into perfiles (id, email, rol)
select id, email, 'COCINA' from auth.users where email = 'cocina@casino-demo.com'
on conflict (id) do update set rol = excluded.rol;

insert into perfiles (id, email, rol)
select id, email, 'ADMIN' from auth.users where email = 'admin@casino-demo.com'
on conflict (id) do update set rol = excluded.rol;

select email, rol from perfiles order by rol;