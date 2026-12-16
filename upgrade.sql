USE internship_management;
ALTER TABLE Internship
 ADD COLUMN IF NOT EXISTS training_field VARCHAR(150) NULL,
 ADD COLUMN IF NOT EXISTS training_type VARCHAR(40) NULL,
 ADD COLUMN IF NOT EXISTS difficulty_level VARCHAR(40) NULL,
 ADD COLUMN IF NOT EXISTS skills_gained TEXT NULL,
 ADD COLUMN IF NOT EXISTS learning_outcomes TEXT NULL,
 ADD COLUMN IF NOT EXISTS certificate_available VARCHAR(40) NULL,
 ADD COLUMN IF NOT EXISTS is_demo TINYINT NOT NULL DEFAULT 0;
UPDATE Internship i JOIN Company c ON c.company_id=i.company_id SET i.is_demo=1 WHERE c.company_name='Tech Solutions';
CREATE TABLE IF NOT EXISTS PreviousTraining (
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
);
