-- Read-only reference queries. Use Django migrations and ORM for normal app work.

-- Application table inventory.
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;

-- Count completed quiz attempts by category (does not expose usernames).
SELECT category, COUNT(*) AS completed_attempts
FROM quizzes_userquizattempt
WHERE completed = 1
GROUP BY category
ORDER BY completed_attempts DESC;

-- Average score by category for completed attempts.
SELECT category, ROUND(AVG(score_percentage), 2) AS average_score
FROM quizzes_userquizattempt
WHERE completed = 1
GROUP BY category
ORDER BY category;

-- Count generated questions by difficulty.
SELECT difficulty, COUNT(*) AS question_count
FROM quizzes_aiquestion
GROUP BY difficulty
ORDER BY difficulty;

-- Inspect SQLite foreign-key declarations.
SELECT m.name AS table_name, f."from" AS column_name,
       f."table" AS referenced_table, f."to" AS referenced_column
FROM sqlite_master AS m
JOIN pragma_foreign_key_list(m.name) AS f
WHERE m.type = 'table'
ORDER BY m.name, f.id;
