-- Esquema Supabase/Postgres do assistente de atendimento e reservas
create table if not exists clientes (
  id bigint generated always as identity primary key,
  telefone text unique not null,
  nome text,
  criado_em timestamptz default now()
);

create table if not exists reservas (
  id bigint generated always as identity primary key,
  telefone text not null,
  nome text not null,
  data text not null,
  hora text not null,
  pessoas int not null check (pessoas between 1 and 30),
  status text not null default 'confirmada',
  criada_em timestamptz default now()
);

create table if not exists mensagens (
  id bigint generated always as identity primary key,
  telefone text not null,
  direcao text not null check (direcao in ('entrada', 'saida')),
  texto text not null,
  criada_em timestamptz default now()
);

create index if not exists idx_reservas_data on reservas (data);
create index if not exists idx_mensagens_tel on mensagens (telefone);
