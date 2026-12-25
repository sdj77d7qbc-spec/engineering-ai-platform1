-- Initial database bootstrap. Alembic migrations manage the real schema.
CREATE TABLE IF NOT EXISTS projects (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(200) NOT NULL,
    client      VARCHAR(200) DEFAULT '',
    description VARCHAR(2000) DEFAULT ''
);
