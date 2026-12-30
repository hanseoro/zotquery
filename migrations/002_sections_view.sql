CREATE VIEW sections_v AS
SELECT
    *,
    grade_a + grade_b + grade_c + grade_d + grade_f AS letter_count
FROM sections;
