-- create_schemas.sql
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS normalized;

-- Berikan hak akses penuh ke user 'posgrest' pada skema-skema ini
GRANT ALL PRIVILEGES ON SCHEMA staging TO posgrest;
GRANT ALL PRIVILEGES ON SCHEMA raw TO posgrest;
GRANT ALL PRIVILEGES ON SCHEMA normalized TO posgrest;

-- Atur default privileges agar tabel yang dibuat nantinya di skema ini
-- juga memiliki hak akses penuh untuk user 'posgrest'
ALTER DEFAULT PRIVILEGES IN SCHEMA staging GRANT ALL ON TABLES TO posgrest;
ALTER DEFAULT PRIVILEGES IN SCHEMA raw GRANT ALL ON TABLES TO posgrest;
ALTER DEFAULT PRIVILEGES IN SCHEMA normalized GRANT ALL ON TABLES TO posgrest;

-- Opsional: Atur search path untuk user 'posgrest'
ALTER ROLE posgrest SET search_path TO staging, raw, normalized, public;