-- The login our agent will use. It can look, but never change anything.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'zotquery_reader') THEN
        CREATE ROLE zotquery_reader LOGIN;
    END IF;
END $$;

ALTER ROLE zotquery_reader SET default_transaction_read_only = on;
ALTER ROLE zotquery_reader SET statement_timeout = '5s';
REVOKE TEMPORARY ON DATABASE zotquery FROM PUBLIC;

GRANT SELECT ON courses, sections_v, section_instructors TO zotquery_reader;
