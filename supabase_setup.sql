-- Rapid Fire Prevention : Supabase > SQL Editor me poora paste karke RUN karein (ek baar)
create table if not exists public.rapid_fire (
  kind        text        not null,
  id          text        not null,
  period      text        not null default '',
  data        jsonb       not null default '{}'::jsonb,
  updated_at  timestamptz not null default now(),
  primary key (kind, id)
);
create index if not exists rapid_fire_kind_period on public.rapid_fire (kind, period);

-- Bahar ka koi data na dekh sake: sirf software ki secret key se access
alter table public.rapid_fire enable row level security;
revoke all on public.rapid_fire from anon, authenticated;
grant select, insert, update, delete on public.rapid_fire to service_role;
