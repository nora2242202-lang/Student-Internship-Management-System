-- Fresh installation only. CREATE DATABASE stops if the name is already in use.
CREATE DATABASE internship_portal_demo CHARACTER SET utf8mb4;
USE internship_portal_demo;
CREATE TABLE University (
 university_id INT AUTO_INCREMENT PRIMARY KEY,
 university_name VARCHAR(150) NOT NULL, location VARCHAR(150), email VARCHAR(190) UNIQUE, phone VARCHAR(30)
) ENGINE=InnoDB;
CREATE TABLE College (
 college_id INT AUTO_INCREMENT PRIMARY KEY, college_name VARCHAR(150) NOT NULL, university_id INT NOT NULL,
 FOREIGN KEY (university_id) REFERENCES University(university_id)
) ENGINE=InnoDB;
CREATE TABLE Department (
 department_id INT AUTO_INCREMENT PRIMARY KEY, department_name VARCHAR(150) NOT NULL, college_id INT NOT NULL,
 FOREIGN KEY (college_id) REFERENCES College(college_id)
) ENGINE=InnoDB;
CREATE TABLE Student (
 student_id INT AUTO_INCREMENT PRIMARY KEY, first_name VARCHAR(100) NOT NULL, last_name VARCHAR(100) NOT NULL,
 email VARCHAR(190) NOT NULL UNIQUE, phone VARCHAR(30), password VARCHAR(255) NOT NULL, department_id INT NOT NULL,
 FOREIGN KEY (department_id) REFERENCES Department(department_id)
) ENGINE=InnoDB;
CREATE TABLE Company (
 company_id INT AUTO_INCREMENT PRIMARY KEY, company_name VARCHAR(150) NOT NULL, location VARCHAR(150),
 email VARCHAR(190) NOT NULL UNIQUE, phone VARCHAR(30), password VARCHAR(255) NOT NULL, description TEXT
) ENGINE=InnoDB;
CREATE TABLE Internship (
 internship_id INT AUTO_INCREMENT PRIMARY KEY, company_id INT NOT NULL, internship_title VARCHAR(200) NOT NULL,
 description TEXT, available_seats INT NOT NULL CHECK (available_seats >= 0),
 start_date DATE NOT NULL, end_date DATE NOT NULL, requirements TEXT, status VARCHAR(20) NOT NULL DEFAULT 'Open',
 training_field VARCHAR(150), training_type VARCHAR(40), difficulty_level VARCHAR(40), skills_gained TEXT,
 learning_outcomes TEXT, certificate_available VARCHAR(40), is_demo TINYINT NOT NULL DEFAULT 0,
 FOREIGN KEY (company_id) REFERENCES Company(company_id), CHECK (end_date >= start_date)
) ENGINE=InnoDB;
CREATE TABLE Application (
 application_id INT AUTO_INCREMENT PRIMARY KEY, student_id INT NOT NULL, internship_id INT NOT NULL,
 application_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, status VARCHAR(20) NOT NULL DEFAULT 'Pending',
 UNIQUE (student_id, internship_id), FOREIGN KEY (student_id) REFERENCES Student(student_id),
 FOREIGN KEY (internship_id) REFERENCES Internship(internship_id)
) ENGINE=InnoDB;
CREATE TABLE Supervisor (
 supervisor_id INT AUTO_INCREMENT PRIMARY KEY, supervisor_name VARCHAR(150) NOT NULL, email VARCHAR(190) NOT NULL UNIQUE,
 phone VARCHAR(30), password VARCHAR(255) NOT NULL, supervisor_type VARCHAR(30) NOT NULL,
 company_id INT, university_id INT, FOREIGN KEY (company_id) REFERENCES Company(company_id),
 FOREIGN KEY (university_id) REFERENCES University(university_id),
 CHECK ((supervisor_type='Company' AND company_id IS NOT NULL AND university_id IS NULL)
 OR (supervisor_type='University' AND university_id IS NOT NULL AND company_id IS NULL))
) ENGINE=InnoDB;
CREATE TABLE Training (
 training_id INT AUTO_INCREMENT PRIMARY KEY, application_id INT NOT NULL UNIQUE, company_supervisor_id INT,
 university_supervisor_id INT, start_date DATE NOT NULL, end_date DATE NOT NULL,
 training_status VARCHAR(30) NOT NULL DEFAULT 'Not Started',
 FOREIGN KEY (application_id) REFERENCES Application(application_id),
 FOREIGN KEY (company_supervisor_id) REFERENCES Supervisor(supervisor_id),
 FOREIGN KEY (university_supervisor_id) REFERENCES Supervisor(supervisor_id),
 CHECK (company_supervisor_id IS NOT NULL OR university_supervisor_id IS NOT NULL), CHECK (end_date >= start_date)
) ENGINE=InnoDB;
CREATE TABLE Evaluation (
 evaluation_id INT AUTO_INCREMENT PRIMARY KEY, training_id INT NOT NULL UNIQUE, score DECIMAL(5,2),
 feedback TEXT, evaluation_date DATE, FOREIGN KEY (training_id) REFERENCES Training(training_id),
 CHECK (score BETWEEN 0 AND 100)
) ENGINE=InnoDB;
CREATE TABLE PreviousTraining (
 previous_training_id INT AUTO_INCREMENT PRIMARY KEY,
 student_id INT NOT NULL,
 company_id INT NOT NULL,
 training_field VARCHAR(150) NOT NULL,
 start_date DATE NOT NULL,
 end_date DATE NOT NULL,
 skills_gained TEXT,
 description TEXT,
 verification_status VARCHAR(20) NOT NULL DEFAULT 'Unverified',
 FOREIGN KEY (student_id) REFERENCES Student(student_id),
 FOREIGN KEY (company_id) REFERENCES Company(company_id),
 UNIQUE (student_id,company_id,training_field,start_date,end_date),
 CHECK (end_date >= start_date)
) ENGINE=InnoDB;
-- Fictional fixtures for an empty demo only.
INSERT INTO University (university_name) VALUES ('Demo University');
INSERT INTO College (college_name, university_id) VALUES ('Demo College', 1);
INSERT INTO Department (department_name, college_id) VALUES ('Data Science', 1);
INSERT INTO Company (company_name,email,password,description) VALUES
 ('Demo Organization','organization@example.invalid','DISABLED_ACCOUNT','Fictional training host');
INSERT INTO Internship (company_id,internship_title,available_seats,start_date,end_date,is_demo)
 VALUES (1,'Data Analysis Demo',3,CURRENT_DATE,DATE_ADD(CURRENT_DATE, INTERVAL 4 WEEK),1);
INSERT INTO Supervisor (supervisor_name,email,password,supervisor_type,university_id)
 VALUES ('Demo Academic Supervisor','supervisor@example.invalid','DISABLED_ACCOUNT','University',1);
