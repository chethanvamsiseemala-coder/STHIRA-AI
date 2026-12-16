begin;
create table if not exists public.round1_probe (id integer primary key check (id = 1));
alter table public.round1_probe enable row level security;
revoke all on public.round1_probe from anon, authenticated;
grant select on public.round1_probe to anon, authenticated;
drop policy if exists read_probe on public.round1_probe;
create policy read_probe on public.round1_probe for select to anon, authenticated using (id = 1);
insert into public.round1_probe values (1) on conflict do nothing;
commit;
