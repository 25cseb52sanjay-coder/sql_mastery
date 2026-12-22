DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
  id INT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  city VARCHAR(64) NOT NULL,
  enrolled_year INT NOT NULL
);

CREATE TABLE courses (
  id INT PRIMARY KEY,
  code VARCHAR(20) NOT NULL UNIQUE,
  title VARCHAR(120) NOT NULL,
  credits INT NOT NULL
);

CREATE TABLE enrollments (
  id INT PRIMARY KEY,
  student_id INT NOT NULL,
  course_id INT NOT NULL,
  grade VARCHAR(2),
  FOREIGN KEY (student_id) REFERENCES students(id),
  FOREIGN KEY (course_id) REFERENCES courses(id)
);

INSERT INTO students (id, full_name, email, city, enrolled_year) VALUES
  (1, 'Ananya Rao', 'ananya@example.edu', 'Chennai', 2025),
  (2, 'Vikram Nair', 'vikram@example.edu', 'Bengaluru', 2025),
  (3, 'Meera Iyer', 'meera@example.edu', 'Chennai', 2024),
  (4, 'Rohan Verma', 'rohan@example.edu', 'Hyderabad', 2026);

INSERT INTO courses (id, code, title, credits) VALUES
  (101, 'CS101', 'Database Systems', 4),
  (102, 'CS102', 'SQL Query Design', 3),
  (103, 'CS201', 'Schema Normalization', 3);

INSERT INTO enrollments (id, student_id, course_id, grade) VALUES
  (1, 1, 101, 'A'),
  (2, 1, 102, 'A'),
  (3, 2, 101, 'B'),
  (4, 3, 103, 'A'),
  (5, 4, 101, NULL);
