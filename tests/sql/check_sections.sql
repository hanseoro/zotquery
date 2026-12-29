\set ON_ERROR_STOP on
\set QUIET on
BEGIN;
INSERT INTO courses VALUES ('TEST1', 'TEST', '1', 1, 'Test', '', 4, 4, '{}', '');

CREATE FUNCTION pg_temp.try(label text, should_work boolean, statement text)
RETURNS text LANGUAGE plpgsql AS $$
DECLARE worked boolean := true; reason text := 'accepted';
BEGIN
    BEGIN
        EXECUTE statement;
    EXCEPTION WHEN integrity_constraint_violation THEN
        worked := false; reason := SQLERRM;
    END;
    RETURN CASE WHEN worked = should_work THEN 'PASS  ' ELSE 'FAIL  ' END
        || label || '  (' || reason || ')';
END $$;

CREATE FUNCTION pg_temp.row(course text, quarter text, code text, a int, gpa text)
RETURNS text LANGUAGE sql AS $$
    SELECT format(
        'INSERT INTO sections (course_id, year, quarter, section_code, grade_a, '
        'grade_b, grade_c, grade_d, grade_f, grade_p, grade_np, grade_w, average_gpa) '
        'VALUES (%L, 2024, %L, %L, %s, 0, 0, 0, 0, 0, 0, 0, %s)',
        course, quarter, code, a, gpa);
$$;

SELECT pg_temp.try('normal section', true, pg_temp.row('TEST1', 'Fall', '00001', 10, '4.0'));
SELECT pg_temp.try('missing GPA is allowed', true, pg_temp.row('TEST1', 'Fall', '00002', 0, 'NULL'));
SELECT pg_temp.try('same code, other term', true, pg_temp.row('TEST1', 'Winter', '00001', 10, '4.0'));
SELECT pg_temp.try('exact duplicate section', false, pg_temp.row('TEST1', 'Fall', '00001', 10, '4.0'));
SELECT pg_temp.try('unknown course', false, pg_temp.row('NOPE9', 'Fall', '00003', 10, '4.0'));
SELECT pg_temp.try('unknown quarter', false, pg_temp.row('TEST1', 'Autumn', '00004', 10, '4.0'));
SELECT pg_temp.try('negative count', false, pg_temp.row('TEST1', 'Fall', '00005', -1, '4.0'));
SELECT pg_temp.try('GPA above 4', false, pg_temp.row('TEST1', 'Fall', '00006', 10, '4.5'));
SELECT CASE WHEN section_code = '00001' THEN 'PASS  ' ELSE 'FAIL  ' END || 'leading zeros kept'
FROM sections WHERE quarter = 'Winter';
ROLLBACK;
