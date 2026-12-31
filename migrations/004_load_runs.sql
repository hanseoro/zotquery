CREATE TABLE load_runs (
    id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    year              smallint NOT NULL,
    started_at        timestamptz NOT NULL DEFAULT now(),
    finished_at       timestamptz,
    status            text NOT NULL DEFAULT 'running'
                      CHECK (status IN ('running', 'done', 'failed')),
    sections_saved    integer,
    sections_skipped  integer
);
