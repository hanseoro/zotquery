CREATE TABLE section_instructors (
    section_id         bigint NOT NULL,
    short_name         text NOT NULL,
    
    PRIMARY KEY (section_id, short_name),

    CONSTRAINT fk_section
    FOREIGN KEY (section_id) REFERENCES sections(id)
    ON DELETE CASCADE
);
