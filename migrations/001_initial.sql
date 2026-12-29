CREATE TABLE courses (
    id                 text PRIMARY KEY,
    department         text NOT NULL,
    course_number      text NOT NULL,
    course_numeric     integer NOT NULL,
    title              text NOT NULL,
    description        text NOT NULL,
    min_units          numeric NOT NULL,
    max_units          numeric NOT NULL,
    prerequisite_tree  jsonb NOT NULL,
    prerequisite_text  text NOT NULL,
    UNIQUE (department, course_number),
    CHECK (min_units <= max_units)
);


CREATE TABLE sections (
    id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    course_id           text NOT NULL REFERENCES courses (id),
    year                smallint NOT NULL,
    quarter             text NOT NULL,
    section_code        text NOT NULL,
    grade_a             smallint NOT NULL CHECK (grade_a >= 0),
    grade_b             smallint NOT NULL CHECK (grade_b >= 0),
    grade_c             smallint NOT NULL CHECK (grade_c >= 0),
    grade_d             smallint NOT NULL CHECK (grade_d >= 0),
    grade_f             smallint NOT NULL CHECK (grade_f >= 0),
    grade_p             smallint NOT NULL CHECK (grade_p >= 0),
    grade_np            smallint NOT NULL CHECK (grade_np >= 0),
    grade_w             smallint NOT NULL CHECK (grade_w >= 0),
    average_gpa         numeric CHECK (average_gpa BETWEEN 0 AND 4),
    CHECK (
            quarter IN ('Fall', 'Winter', 'Spring', 'Summer1', 'Summer10wk', 'Summer2')
    ),
    UNIQUE (year, quarter, section_code)
);