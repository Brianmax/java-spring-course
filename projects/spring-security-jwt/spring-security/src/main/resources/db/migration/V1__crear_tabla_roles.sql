create table if not exists roles (
    id UUID primary key default gen_random_uuid(),
    name varchar unique not null,
    description varchar
);
