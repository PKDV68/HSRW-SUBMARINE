-- HSRW Submarine · Trim calculator: shared storage
-- Run once in Supabase: Dashboard > SQL Editor > New query > paste > Run.

create table if not exists public.trim_configs (
  id          uuid primary key,
  workspace   text not null,              -- the team code
  name        text not null,
  data        jsonb not null,             -- items + settings
  updated_by  text,
  updated_at  timestamptz not null default now()
);
create index if not exists trim_configs_workspace on public.trim_configs (workspace);

-- Row level security: a request only sees and changes rows whose workspace
-- equals the team code the page sends in the x-team-code header.
-- So the team code works like a shared password.
alter table public.trim_configs enable row level security;

drop policy if exists "team code access" on public.trim_configs;
create policy "team code access" on public.trim_configs
  for all to anon
  using (
    workspace = coalesce(current_setting('request.headers', true)::json ->> 'x-team-code', '')
  )
  with check (
    length(workspace) >= 8
    and workspace = coalesce(current_setting('request.headers', true)::json ->> 'x-team-code', '')
  );
