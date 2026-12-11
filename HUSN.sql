DROP DATABASE IF EXISTS HUSN;
CREATE DATABASE HUSN;
USE HUSN;
-- Users
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    age INTEGER NOT NULL,
    gender VARCHAR(50) NOT NULL,
    height DECIMAL(5,2) NOT NULL,
    weight DECIMAL(5,2) NOT NULL,
    location VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE
);

-- WORKOUT ROUTINE
CREATE TABLE IF NOT EXISTS workout_routine (
    routine_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    description VARCHAR(255) NOT NULL,
    create_date DATE NOT NULL
);

-- WORKOUT SESSION
CREATE TABLE IF NOT EXISTS workout_session (
    session_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    routine_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (routine_id) REFERENCES workout_routine(routine_id)
);
-- WORKOUT EXERCISE

CREATE TABLE IF NOT EXISTS workout_exercise (
    exercise_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    routine_id INTEGER NOT NULL,
    exercise_name VARCHAR(255) NOT NULL,
    FOREIGN KEY (routine_id) REFERENCES workout_routine(routine_id)
);
-- WORKOUT SET
CREATE TABLE IF NOT EXISTS workout_set (
    set_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    reps INTEGER NOT NULL,
    weight DECIMAL(5,2) NOT NULL,
    duration INTEGER NOT NULL,
    FOREIGN KEY (exercise_id) REFERENCES workout_exercise(exercise_id)
);
-- HEALTH METRIC
CREATE TABLE IF NOT EXISTS health_metric (
    metric_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    bmi DECIMAL(5,2) NOT NULL,
    body_fat_percentage DECIMAL(5,2) NOT NULL,
    recorded_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
-- GOALS
CREATE TABLE IF NOT EXISTS goals (
    goal_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    set_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,
    weight DECIMAL(5,2) NOT NULL,
    reps INTEGER NOT NULL,
    duration INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (set_id) REFERENCES workout_set(set_id),
    FOREIGN KEY (exercise_id) REFERENCES workout_exercise(exercise_id)
);
-- LEADERBOARD
CREATE TABLE IF NOT EXISTS leaderboard (
    leaderboard_id INTEGER AUTO_INCREMENT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    rank_position INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
-- INSERT DATA

INSERT INTO users (name, email, password_hash, age, gender, height, weight, location) VALUES
('Aarav', 'aarav@gmail.com', SHA2('Pass123@', 256), 22, 'Male', 175.50, 70.20, 'Delhi'),
('Riya', 'riya@gmail.com', SHA2('Pass123@', 256), 24, 'Female', 162.30, 55.00, 'Mumbai'),
('Kabir', 'kabir@gmail.com', SHA2('Pass123@', 256), 26, 'Male', 180.00, 78.40, 'Bangalore'),
('Ananya', 'ananya@gmail.com', SHA2('Pass123@', 256), 23, 'Female', 168.20, 60.10, 'Pune'),
('Viren', 'viren@gmail.com', SHA2('Pass123@', 256), 21, 'Male', 172.80, 68.00, 'Gurugram');

INSERT INTO users (name, email, password_hash, age, gender, height, weight, location, is_admin) VALUES
('System Admin', 'admin@husn.com', SHA2('Pass123@', 256), 99, 'Other', 200.0, 100.0, 'Headquarters', TRUE);

INSERT INTO workout_routine (description, create_date) VALUES
('Chest Workout', '2026-01-01'),
('Leg Workout', '2026-01-02'),
('Back Workout', '2026-01-03'),
('Cardio Routine', '2026-01-04'),
('Full Body Routine', '2026-01-05');

INSERT INTO workout_session (user_id, routine_id) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4),
(5, 5);

INSERT INTO workout_exercise (routine_id, exercise_name) VALUES
(1, 'Bench Press'),
(2, 'Squats'),
(3, 'Deadlift'),
(4, 'Running'),
(5, 'Burpees'),
(1, 'Dumbell Curls');

INSERT INTO workout_set (exercise_id, reps, weight, duration) VALUES
(1, 10, 60.00, 60),
(2, 12, 80.00, 70),
(3, 8, 100.00, 80),
(4, 15, 0.00, 30),
(5, 20, 0.00, 40);

INSERT INTO health_metric (user_id, bmi, body_fat_percentage, recorded_date) VALUES
(1, 22.50, 18.20, '2026-01-01'),
(2, 21.00, 20.50, '2026-01-02'),
(3, 24.10, 22.00, '2026-01-03'),
(4, 23.00, 21.30, '2026-01-04'),
(5, 22.80, 19.00, '2026-01-05');

INSERT INTO goals (user_id, set_id, exercise_id, weight, reps, duration) VALUES
(1, 1, 1, 65.00, 12, 60),
(2, 2, 2, 85.00, 10, 70),
(3, 3, 3, 110.00, 6, 80),
(4, 4, 4, 0.00, 20, 30),
(5, 5, 5, 0.00, 25, 40);

INSERT INTO leaderboard (user_id, rank_position) VALUES
(3, 1),
(1, 2),
(4, 3),
(2, 4),
(5, 5);
-- DISPLAY DATA
SHOW TABLES;
SELECT * FROM users;
SELECT * FROM workout_routine;
SELECT * FROM workout_session;
SELECT * FROM workout_exercise;
SELECT * FROM workout_set;
SELECT * FROM health_metric;
SELECT * FROM goals;
SELECT * FROM leaderboard;

-- 1. Retrieve all users who are older than 22
SELECT * 
FROM users
WHERE age > 22;


-- 2. Display the names and locations of all female users
SELECT name, location
FROM users
WHERE gender = 'Female';


-- 3. Show all workout routines created after 2026-01-02
SELECT *
FROM workout_routine
WHERE create_date > '2026-01-02';


-- 4. List each workout session along with the user name and routine description
SELECT u.name, wr.description
FROM workout_session ws
JOIN users u ON ws.user_id = u.user_id
JOIN workout_routine wr ON ws.routine_id = wr.routine_id;


-- 5. Display all exercises along with their routine description
SELECT we.exercise_name, wr.description
FROM workout_exercise we
JOIN workout_routine wr ON we.routine_id = wr.routine_id;


-- 6. Find exercises where the weight used is greater than 70 kg
SELECT *
FROM workout_set
WHERE weight > 70;


-- 7. Show the BMI and body fat percentage for each user
SELECT u.name, hm.bmi, hm.body_fat_percentage
FROM health_metric hm
JOIN users u ON hm.user_id = u.user_id;


-- 8. Display goals set by each user including exercise name
SELECT u.name, we.exercise_name, g.weight, g.reps, g.duration
FROM goals g
JOIN users u ON g.user_id = u.user_id
JOIN workout_exercise we ON g.exercise_id = we.exercise_id;


-- 9. Show the leaderboard with user names and their rank
SELECT u.name, l.rank_position
FROM leaderboard l
JOIN users u ON l.user_id = u.user_id
ORDER BY l.rank_position;


-- 10. Count the total number of users in the database
SELECT COUNT(*) AS total_users
FROM users; 

-- 11. avg bmi of all user 
SELECT AVG(bmi) AS average_bmi
FROM health_metric;

-- 12. max weight lifted in any workout 
SELECT MAX(weight) AS max_weight_lifted
FROM workout_set;

-- 13. total number of exc in each worout 

SELECT routine_id, COUNT(*) AS total_exercises
FROM workout_exercise
GROUP BY routine_id;


-- 14. display total nmumber of exec in each workout routine 
SELECT u.name, COUNT(ws.session_id) AS total_sessions
FROM users u
JOIN workout_session ws ON u.user_id = ws.user_id
GROUP BY u.name;

-- 15. Find users whose BMI is greater than the average BMI
SELECT u.name, hm.bmi
FROM users u
JOIN health_metric hm ON u.user_id = hm.user_id
WHERE hm.bmi > (
    SELECT AVG(bmi) FROM health_metric
);
-- 16. Display exercises where the number of reps is greater than 10
SELECT we.exercise_name, ws.reps
FROM workout_set ws
JOIN workout_exercise we ON ws.exercise_id = we.exercise_id
WHERE ws.reps > 10;

-- 17. Show the total weight lifted for each exercise
SELECT we.exercise_name, SUM(ws.weight * ws.reps) AS total_weight_lifted
FROM workout_set ws
JOIN workout_exercise we ON ws.exercise_id = we.exercise_id
GROUP BY we.exercise_name;

-- 18. Find the user with the highest BMI
SELECT u.name, hm.bmi
FROM users u
JOIN health_metric hm ON u.user_id = hm.user_id
ORDER BY hm.bmi DESC
LIMIT 1;

-- 19. Find routines that contain more than one exercise
SELECT routine_id, COUNT(*) AS exercise_count
FROM workout_exercise
GROUP BY routine_id
HAVING COUNT(*) > 1;

-- 20. Display the average weight used per exercise

SELECT we.exercise_name, AVG(ws.weight) AS avg_weight
FROM workout_set ws
JOIN workout_exercise we ON ws.exercise_id = we.exercise_id
GROUP BY we.exercise_name;



