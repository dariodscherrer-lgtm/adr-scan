-- ADR Scan – Datenbank für mehrere Firmen (Supabase / Postgres)
-- Jede Firma sieht nur ihre eigenen Daten (Row Level Security).
-- Einmal im Supabase SQL-Editor ausführen.

-- ---------- Tabellen ----------
create table if not exists public.firms (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  address text not null default '',
  paper_lang text not null default 'de',
  created_at timestamptz not null default now()
);

create table if not exists public.members (
  user_id uuid primary key references auth.users on delete cascade,
  firm_id uuid not null references public.firms on delete cascade,
  role text not null check (role in ('admin','worker')),
  display_name text not null default '',
  created_at timestamptz not null default now()
);
create index if not exists members_firm_idx on public.members(firm_id);

create table if not exists public.super_admins (
  user_id uuid primary key references auth.users on delete cascade
);

create table if not exists public.invites (
  code text primary key,
  firm_id uuid not null references public.firms on delete cascade,
  role text not null check (role in ('admin','worker')),
  single_use boolean not null default false,
  used_count int not null default 0,
  revoked boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists invites_firm_idx on public.invites(firm_id);

create table if not exists public.products (
  id bigint generated always as identity primary key,
  firm_id uuid not null references public.firms on delete cascade,
  pos int not null default 0,
  data jsonb not null
);
create index if not exists products_firm_idx on public.products(firm_id);

create table if not exists public.learned_codes (
  firm_id uuid not null references public.firms on delete cascade,
  code text not null,
  family text not null,
  created_by uuid default auth.uid(),
  created_at timestamptz not null default now(),
  primary key (firm_id, code)
);

create table if not exists public.papers (
  id bigint generated always as identity primary key,
  firm_id uuid not null references public.firms on delete cascade,
  user_id uuid default auth.uid(),
  created_at timestamptz not null default now(),
  vehicle text,
  points numeric,
  data jsonb not null
);
create index if not exists papers_firm_idx on public.papers(firm_id, created_at desc);

-- ---------- Hilfsfunktionen ----------
create or replace function public.my_firm() returns uuid
language sql stable security definer set search_path = public as $$
  select firm_id from members where user_id = auth.uid()
$$;

create or replace function public.is_firm_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from members where user_id = auth.uid() and role = 'admin')
$$;

create or replace function public.is_super() returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from super_admins where user_id = auth.uid())
$$;

create or replace function public.new_code() returns text
language sql volatile set search_path = public as $$
  select substr(replace(gen_random_uuid()::text, '-', ''), 1, 14)
$$;

-- ---------- Zugriffsregeln ----------
alter table public.firms         enable row level security;
alter table public.members       enable row level security;
alter table public.super_admins  enable row level security;
alter table public.invites       enable row level security;
alter table public.products      enable row level security;
alter table public.learned_codes enable row level security;
alter table public.papers        enable row level security;

drop policy if exists firms_read on public.firms;
create policy firms_read on public.firms for select to authenticated using (id = my_firm() or is_super());
drop policy if exists firms_update on public.firms;
create policy firms_update on public.firms for update to authenticated using (id = my_firm() and is_firm_admin()) with check (id = my_firm());

drop policy if exists members_read on public.members;
create policy members_read on public.members for select to authenticated using (firm_id = my_firm());
drop policy if exists members_delete on public.members;
create policy members_delete on public.members for delete to authenticated using (firm_id = my_firm() and is_firm_admin() and user_id <> auth.uid());
drop policy if exists members_update_self on public.members;
create policy members_update_self on public.members for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
-- Mitglieder dürfen nur ihren Namen ändern, nicht Rolle oder Firma
revoke update on public.members from authenticated, anon;
grant update (display_name) on public.members to authenticated;

drop policy if exists super_read on public.super_admins;
create policy super_read on public.super_admins for select to authenticated using (user_id = auth.uid());

drop policy if exists invites_read on public.invites;
create policy invites_read on public.invites for select to authenticated using (firm_id = my_firm() and is_firm_admin());
drop policy if exists invites_update on public.invites;
create policy invites_update on public.invites for update to authenticated using (firm_id = my_firm() and is_firm_admin()) with check (firm_id = my_firm());

drop policy if exists products_read on public.products;
create policy products_read on public.products for select to authenticated using (firm_id = my_firm());
drop policy if exists products_write on public.products;
create policy products_write on public.products for all to authenticated using (firm_id = my_firm() and is_firm_admin()) with check (firm_id = my_firm() and is_firm_admin());

drop policy if exists codes_read on public.learned_codes;
create policy codes_read on public.learned_codes for select to authenticated using (firm_id = my_firm());
drop policy if exists codes_insert on public.learned_codes;
create policy codes_insert on public.learned_codes for insert to authenticated with check (firm_id = my_firm());
drop policy if exists codes_update on public.learned_codes;
create policy codes_update on public.learned_codes for update to authenticated using (firm_id = my_firm()) with check (firm_id = my_firm());

drop policy if exists papers_read on public.papers;
create policy papers_read on public.papers for select to authenticated using (firm_id = my_firm());
drop policy if exists papers_insert on public.papers;
create policy papers_insert on public.papers for insert to authenticated with check (firm_id = my_firm() and user_id = auth.uid());

-- ---------- Funktionen für die App ----------

-- Alles, was die App nach dem Login braucht, in einem Aufruf
create or replace function public.my_context() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object(
    'is_super', is_super(),
    'member', (select json_build_object('role', m.role, 'display_name', m.display_name,
                 'firm', json_build_object('id', f.id, 'name', f.name, 'address', f.address, 'paper_lang', f.paper_lang))
               from members m join firms f on f.id = m.firm_id where m.user_id = auth.uid())
  )
$$;

-- Infos zu einer Einladung (auch ohne Login lesbar, nur Firmenname und Rolle)
create or replace function public.invite_info(p_code text) returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('firm', f.name, 'role', i.role)
  from invites i join firms f on f.id = i.firm_id
  where i.code = p_code and not i.revoked and (not i.single_use or i.used_count = 0)
$$;

-- Einladung annehmen
create or replace function public.join_firm(p_code text, p_name text) returns json
language plpgsql security definer set search_path = public as $$
declare inv invites%rowtype;
begin
  if auth.uid() is null then raise exception 'not_logged_in'; end if;
  select * into inv from invites where code = p_code and not revoked and (not single_use or used_count = 0) for update;
  if not found then raise exception 'invite_invalid'; end if;
  if inv.role = 'admin' and coalesce((auth.jwt() ->> 'is_anonymous')::boolean, false) then
    raise exception 'admin_needs_email';
  end if;
  insert into members (user_id, firm_id, role, display_name)
  values (auth.uid(), inv.firm_id, inv.role, coalesce(p_name, ''))
  on conflict (user_id) do update set firm_id = excluded.firm_id, role = excluded.role,
    display_name = coalesce(nullif(excluded.display_name, ''), members.display_name);
  update invites set used_count = used_count + 1 where code = inv.code;
  return my_context();
end $$;

-- Firmen-Admin: Einladungslink erstellen (Arbeiter = mehrfach nutzbar, Admin = einmalig)
create or replace function public.create_invite(p_role text) returns text
language plpgsql security definer set search_path = public as $$
declare c text;
begin
  if not is_firm_admin() then raise exception 'not_admin'; end if;
  if p_role not in ('admin','worker') then raise exception 'bad_role'; end if;
  c := new_code();
  insert into invites (code, firm_id, role, single_use) values (c, my_firm(), p_role, p_role = 'admin');
  return c;
end $$;

-- Super-Admin (Dario): neue Firma anlegen, gibt Admin-Einladungscode zurück
create or replace function public.create_firm(p_name text, p_address text) returns text
language plpgsql security definer set search_path = public as $$
declare fid uuid; c text;
begin
  if not is_super() then raise exception 'not_super'; end if;
  insert into firms (name, address) values (p_name, coalesce(p_address, '')) returning id into fid;
  c := new_code();
  insert into invites (code, firm_id, role, single_use) values (c, fid, 'admin', true);
  return c;
end $$;

-- Super-Admin: alle Firmen mit Anzahl Mitglieder und Produkte
create or replace function public.list_firms() returns json
language sql stable security definer set search_path = public as $$
  select case when is_super() then coalesce(json_agg(x order by x.created_at desc), '[]'::json) else '[]'::json end from (
    select f.id, f.name, f.created_at,
      (select count(*) from members m where m.firm_id = f.id) as members,
      (select count(*) from products p where p.firm_id = f.id) as products
    from firms f) x
$$;

-- Super-Admin: neuen Admin-Link für eine bestehende Firma
create or replace function public.super_admin_invite(p_firm uuid) returns text
language plpgsql security definer set search_path = public as $$
declare c text;
begin
  if not is_super() then raise exception 'not_super'; end if;
  c := new_code();
  insert into invites (code, firm_id, role, single_use) values (c, p_firm, 'admin', true);
  return c;
end $$;

-- Firmen-Admin: Produktliste komplett ersetzen (Excel-Import)
create or replace function public.replace_products(p_rows jsonb) returns int
language plpgsql security definer set search_path = public as $$
declare fid uuid := my_firm(); n int;
begin
  if not is_firm_admin() then raise exception 'not_admin'; end if;
  if jsonb_typeof(p_rows) <> 'array' then raise exception 'bad_rows'; end if;
  delete from products where firm_id = fid;
  insert into products (firm_id, pos, data)
  select fid, (r.ord - 1)::int, r.val from jsonb_array_elements(p_rows) with ordinality as r(val, ord);
  get diagnostics n = row_count;
  return n;
end $$;

-- Funktionen nur für angemeldete Nutzer; invite_info auch ohne Login
revoke execute on all functions in schema public from public, anon;
grant execute on all functions in schema public to authenticated;
grant execute on function public.invite_info(text) to anon;

-- Super-Admin: Firma mit allen Daten löschen
create or replace function public.delete_firm(p_firm uuid) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_super() then raise exception 'not_super'; end if;
  delete from firms where id = p_firm;   -- Produkte, Mitarbeiter, Einladungen, Codes, Archiv werden mitgelöscht (cascade)
  return found;
end $$;
revoke execute on function public.delete_firm(uuid) from public, anon;
grant execute on function public.delete_firm(uuid) to authenticated;

-- Super-Admin: Produktliste einer beliebigen Firma ersetzen (Excel-Import)
create or replace function public.super_replace_products(p_firm uuid, p_rows jsonb) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_super() then raise exception 'not_super'; end if;
  if jsonb_typeof(p_rows) <> 'array' then raise exception 'bad_rows'; end if;
  if not exists(select 1 from firms where id = p_firm) then raise exception 'no_firm'; end if;
  delete from products where firm_id = p_firm;
  insert into products (firm_id, pos, data)
  select p_firm, (r.ord - 1)::int, r.val from jsonb_array_elements(p_rows) with ordinality as r(val, ord);
  get diagnostics n = row_count;
  return n;
end $$;

-- Super-Admin: Produktliste einer beliebigen Firma lesen (Excel-Export)
create or replace function public.super_firm_products(p_firm uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_super() then raise exception 'not_super'; end if;
  return coalesce((select jsonb_agg(data order by pos) from products where firm_id = p_firm), '[]'::jsonb);
end $$;

revoke execute on function public.super_replace_products(uuid, jsonb) from public, anon;
grant execute on function public.super_replace_products(uuid, jsonb) to authenticated;
revoke execute on function public.super_firm_products(uuid) from public, anon;
grant execute on function public.super_firm_products(uuid) to authenticated;
-- Super-Admin: Produktliste einer beliebigen Firma ersetzen (Excel-Import)
create or replace function public.super_replace_products(p_firm uuid, p_rows jsonb) returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if not is_super() then raise exception 'not_super'; end if;
  if jsonb_typeof(p_rows) <> 'array' then raise exception 'bad_rows'; end if;
  if not exists(select 1 from firms where id = p_firm) then raise exception 'no_firm'; end if;
  delete from products where firm_id = p_firm;
  insert into products (firm_id, pos, data)
  select p_firm, (r.ord - 1)::int, r.val from jsonb_array_elements(p_rows) with ordinality as r(val, ord);
  get diagnostics n = row_count;
  return n;
end $$;

-- Super-Admin: Produktliste einer beliebigen Firma lesen (Excel-Export)
create or replace function public.super_firm_products(p_firm uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_super() then raise exception 'not_super'; end if;
  return coalesce((select jsonb_agg(data order by pos) from products where firm_id = p_firm), '[]'::jsonb);
end $$;

revoke execute on function public.super_replace_products(uuid, jsonb) from public, anon;
grant execute on function public.super_replace_products(uuid, jsonb) to authenticated;
revoke execute on function public.super_firm_products(uuid) from public, anon;
grant execute on function public.super_firm_products(uuid) to authenticated;
-- ---------- Standorte (Werke) mit eigener Absenderadresse ----------
create table if not exists public.locations (
  id uuid primary key default gen_random_uuid(),
  firm_id uuid not null references public.firms on delete cascade,
  name text not null,
  address text not null default '',
  pos int not null default 0,
  created_at timestamptz not null default now()
);
create index if not exists locations_firm_idx on public.locations(firm_id, pos);
alter table public.locations enable row level security;
drop policy if exists locations_read on public.locations;
create policy locations_read on public.locations for select to authenticated using (firm_id = my_firm() or is_super());
drop policy if exists locations_write on public.locations;
create policy locations_write on public.locations for all to authenticated
  using ((firm_id = my_firm() and is_firm_admin()) or is_super())
  with check ((firm_id = my_firm() and is_firm_admin()) or is_super());

alter table public.members add column if not exists location_id uuid references public.locations on delete set null;

-- Eigener Standort wählen (jeder Mitarbeiter für sich)
create or replace function public.set_my_location(p_loc uuid) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  update members m set location_id = p_loc
   where m.user_id = auth.uid()
     and (p_loc is null or exists(select 1 from locations l where l.id = p_loc and l.firm_id = m.firm_id));
  return found;
end $$;

-- Standortliste ersetzen (Excel-Import). Gleicher Name = gleicher Standort (Mitarbeiter behalten ihre Wahl).
create or replace function public.replace_locations(p_firm uuid, p_rows jsonb) returns int
language plpgsql security definer set search_path = public as $$
declare r record; n int := 0; names text[];
begin
  if not (is_super() or (p_firm = my_firm() and is_firm_admin())) then raise exception 'not_admin'; end if;
  if jsonb_typeof(p_rows) <> 'array' then raise exception 'bad_rows'; end if;
  select coalesce(array_agg(trim(x->>'name')), '{}') into names from jsonb_array_elements(p_rows) x;
  delete from locations where firm_id = p_firm and not (name = any(names));
  for r in select trim(x->>'name') as name, coalesce(x->>'address','') as address, (ord - 1)::int as pos
           from jsonb_array_elements(p_rows) with ordinality as t(x, ord) loop
    if r.name is null or r.name = '' then continue; end if;
    update locations set address = r.address, pos = r.pos where firm_id = p_firm and name = r.name;
    if not found then insert into locations (firm_id, name, address, pos) values (p_firm, r.name, r.address, r.pos); end if;
    n := n + 1;
  end loop;
  return n;
end $$;

-- Super-Admin: Standorte einer Firma lesen
create or replace function public.super_firm_locations(p_firm uuid) returns jsonb
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_super() then raise exception 'not_super'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('name', name, 'address', address) order by pos) from locations where firm_id = p_firm), '[]'::jsonb);
end $$;

-- Kontext jetzt mit gewähltem Standort
create or replace function public.my_context() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object(
    'is_super', is_super(),
    'member', (select json_build_object('role', m.role, 'display_name', m.display_name, 'location_id', m.location_id,
                 'firm', json_build_object('id', f.id, 'name', f.name, 'address', f.address, 'paper_lang', f.paper_lang))
               from members m join firms f on f.id = m.firm_id where m.user_id = auth.uid())
  )
$$;

revoke execute on function public.set_my_location(uuid) from public, anon;
grant execute on function public.set_my_location(uuid) to authenticated;
revoke execute on function public.replace_locations(uuid, jsonb) from public, anon;
grant execute on function public.replace_locations(uuid, jsonb) to authenticated;
revoke execute on function public.super_firm_locations(uuid) from public, anon;
grant execute on function public.super_firm_locations(uuid) to authenticated;
notify pgrst, 'reload schema';

-- ---------- Offener Modus (Login aus) ----------
-- Einschalten:  insert into app_settings(key,value) select 'open_firm', jsonb_build_object('firm_id', id) from firms where name='KIBAG Bauleistungen AG'
--               on conflict (key) do update set value = excluded.value;
-- Ausschalten:  delete from app_settings where key = 'open_firm';
create table if not exists public.app_settings (key text primary key, value jsonb, updated_at timestamptz not null default now());
alter table public.app_settings enable row level security;
create or replace function public.open_mode() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when s.value is null then null else jsonb_build_object(
    'firm', (select jsonb_build_object('id', f.id, 'name', f.name, 'address', f.address, 'paper_lang', f.paper_lang) from firms f where f.id = (s.value->>'firm_id')::uuid),
    'products', coalesce((select jsonb_agg(p.data order by p.pos) from products p where p.firm_id = (s.value->>'firm_id')::uuid), '[]'::jsonb),
    'locations', coalesce((select jsonb_agg(jsonb_build_object('id', l.id, 'name', l.name, 'address', l.address, 'pos', l.pos) order by l.pos) from locations l where l.firm_id = (s.value->>'firm_id')::uuid), '[]'::jsonb)
  ) end
  from (select (select value from app_settings where key = 'open_firm') as value) s
$$;
grant execute on function public.open_mode() to anon, authenticated;

-- ---------- Nutzungs-Statistik ohne Cookies (Migration usage_stats_no_cookies) ----------
-- Tabellen usage_devices / usage_daily, Funktionen track(device, firm, loc, kind) für anon+authenticated
-- und super_stats() nur für den Super-Admin. Keine persönlichen Daten, nur zufällige Geräte-IDs.
-- Vollständiger SQL-Text: siehe Supabase → Database → Migrations → usage_stats_no_cookies

-- ---------- Super-Admin-Übersicht (Migration super_dashboard) ----------
-- super_overview(): Firmen mit Zahlen, Konten, Login-Status, neueste Papiere (nur Super-Admin)
-- super_set_open(p_firm): Login aus (offen für Firma) bzw. p_firm = null → Login wieder an

-- ---------- PDF-Archiv in der Cloud (Migrationen papers_pdf_storage, save_paper_null_fix) ----------
-- papers.pdf_path, privater Speicher-Bucket 'papers' (Ordner = firm_id), save_paper(...) für Mitglieder und offenen Modus,
-- super_papers(firm) für das Archiv im Super-Admin, open_firm_id()
