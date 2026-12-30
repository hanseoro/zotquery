SELECT 
    c.department ||' '|| c.course_number AS course, 
    round(SUM(s.average_gpa*s.letter_count)/sum(s.letter_count),3) AS weighted_gpa,
    sum(s.letter_count) AS letter_grades
FROM sections_v s
JOIN courses c ON c.id = s.course_id
WHERE c.department = 'STATS'
    AND s.average_gpa IS NOT NULL
    AND c.course_numeric BETWEEN 100 AND 199
    AND s.year = 2025
GROUP BY c.id
HAVING sum(s.letter_count) >= 30
ORDER BY SUM(s.average_gpa*s.letter_count)/sum(s.letter_count) DESC 
LIMIT 5;

