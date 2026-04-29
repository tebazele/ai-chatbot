-- Hammer & Hearth Renovations demo database
-- Schema and seed data for the QA-for-non-deterministic-systems talk

CREATE TABLE customers (
    id           INTEGER PRIMARY KEY,
    name         TEXT    NOT NULL,
    email        TEXT    NOT NULL,
    city         TEXT    NOT NULL,
    state        TEXT    NOT NULL,
    created_date TEXT    NOT NULL
);

CREATE TABLE jobs (
    id              INTEGER PRIMARY KEY,
    customer_id     INTEGER NOT NULL REFERENCES customers(id),
    job_type        TEXT    NOT NULL,
    description     TEXT    NOT NULL,
    quoted_amount   REAL    NOT NULL,
    final_amount    REAL,
    status          TEXT    NOT NULL,
    start_date      TEXT,
    completion_date TEXT
);

INSERT INTO customers (id, name, email, city, state, created_date) VALUES
    (1, 'Sarah Whitcomb',   'sarah.whitcomb@example.com',   'Boise',    'ID', '2024-01-15'),
    (2, 'Marcus Delgado',   'marcus.delgado@example.com',   'Meridian', 'ID', '2024-02-08'),
    (3, 'Priya Ramaswamy',  'priya.r@example.com',          'Eagle',    'ID', '2024-03-22'),
    (4, 'Dale Hutchinson',  'dale.h@example.com',           'Nampa',    'ID', '2024-05-04'),
    (5, 'Elena Moretti',    'elena.moretti@example.com',    'Boise',    'ID', '2024-07-19'),
    (6, 'Thomas Yazzie',    'tyazzie@example.com',          'Caldwell', 'ID', '2024-09-11'),
    (7, 'Grace Okafor',     'grace.okafor@example.com',     'Meridian', 'ID', '2025-01-06'),
    (8, 'Brandon Pickett',  'b.pickett@example.com',        'Boise',    'ID', '2025-03-30');

INSERT INTO jobs (id, customer_id, job_type, description, quoted_amount, final_amount, status, start_date, completion_date) VALUES
    (1,  1, 'kitchen remodel',  'Full gut, custom cabinets, quartz counters',         42500.00, 44800.00, 'completed',   '2024-02-01', '2024-04-12'),
    (2,  1, 'bathroom remodel', 'Master bath: walk-in shower, double vanity',         18900.00, 19250.00, 'completed',   '2024-06-10', '2024-07-22'),
    (3,  2, 'deck',             '400 sq ft cedar deck with built-in benches',         12400.00, 12400.00, 'completed',   '2024-04-05', '2024-05-01'),
    (4,  2, 'roofing',          'Architectural shingle replacement, 2400 sq ft',      16800.00, 17600.00, 'completed',   '2024-08-15', '2024-08-28'),
    (5,  3, 'kitchen remodel',  'Open-concept conversion, island, butler pantry',     67200.00, 71400.00, 'completed',   '2024-05-20', '2024-08-30'),
    (6,  3, 'flooring',         'Engineered hardwood throughout main floor',           9800.00,  9800.00, 'completed',   '2024-09-15', '2024-10-02'),
    (7,  4, 'bathroom remodel', 'Hall bath refresh, new tile, vanity',                 8400.00,  8950.00, 'completed',   '2024-06-01', '2024-06-25'),
    (8,  4, 'siding',           'Full house fiber cement siding replacement',         28500.00,     NULL, 'in_progress', '2026-04-01', NULL),
    (9,  5, 'kitchen remodel',  'Mid-range refresh: paint, hardware, countertops',    21300.00, 22100.00, 'completed',   '2024-10-08', '2024-11-15'),
    (10, 5, 'deck',             'Composite deck with pergola',                        18700.00,     NULL, 'quoted',       NULL,         NULL),
    (11, 6, 'roofing',          'Metal roof install, 1900 sq ft',                     22400.00, 23800.00, 'completed',   '2025-03-10', '2025-03-28'),
    (12, 6, 'flooring',         'LVP install, basement finish',                        6200.00,  6200.00, 'cancelled',    NULL,         NULL),
    (13, 7, 'bathroom remodel', 'Two-bath remodel package',                           34500.00, 36750.00, 'completed',   '2025-04-12', '2025-07-08'),
    (14, 7, 'kitchen remodel',  'Galley to U-shape conversion',                       38900.00,     NULL, 'in_progress', '2026-02-15', NULL),
    (15, 8, 'deck',             'Multi-level redwood deck with hot tub pad',          24600.00,     NULL, 'quoted',       NULL,         NULL);
