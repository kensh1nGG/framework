-- ПР7. Прикладная схема SQLite, без Django ORM.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS routes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    region TEXT NOT NULL,
    distance_km REAL NOT NULL CHECK(distance_km > 0),
    max_people INTEGER NOT NULL CHECK(max_people > 0),
    difficulty TEXT NOT NULL,
    is_open INTEGER NOT NULL CHECK(is_open IN (0,1)),
    description TEXT
);
CREATE TABLE IF NOT EXISTS tourists (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    email TEXT NOT NULL COLLATE NOCASE UNIQUE
);
CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY,
    route_id INTEGER NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    tourist_id INTEGER NOT NULL REFERENCES tourists(id) ON DELETE RESTRICT,
    date TEXT NOT NULL CHECK(length(date) = 10),
    people INTEGER NOT NULL CHECK(people > 0),
    is_cancelled INTEGER NOT NULL DEFAULT 0 CHECK(is_cancelled IN (0,1))
);
CREATE INDEX IF NOT EXISTS idx_route_region ON routes(region);
CREATE INDEX IF NOT EXISTS idx_route_distance ON routes(distance_km);
CREATE INDEX IF NOT EXISTS idx_trip_route_date ON trips(route_id,date);
CREATE UNIQUE INDEX IF NOT EXISTS unique_active_tourist_date
ON trips(tourist_id,date) WHERE is_cancelled = 0;
