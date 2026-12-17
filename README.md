![Student Internship Management System](Student%20Internship%20Management%20System.png)
# University Student Internship Management System
<img width="1920" height="932" alt="image" src="https://github.com/user-attachments/assets/fb6a67c2-2505-446f-af1b-4679f7a56c78" />

A local Database course project by Noor Ahmed, University of Baghdad, College of Excellence, Department of Data Science. Built with Flask, Jinja and MariaDB on XAMPP.

Students can browse organizations, compare opportunities, apply and record previous training. Companies manage openings and applications. Supervisors track assigned training and evaluations. Administrators can view aggregate statistics. Self-reported training is marked **Unverified**.


## Database Design

<img width="4981" height="2001" alt="Internship_ERD_Updated" src="https://github.com/user-attachments/assets/bee7e990-6d30-4ef9-975c-e91811a70a5a" />

## Run on Windows (CMD)

1. Start MariaDB/MySQL in XAMPP (also start Apache if using phpMyAdmin).
2. **First-time installation:** import `database/setup.sql` in phpMyAdmin on a server where `internship_portal_demo` does not exist. This starter schema is reconstructed from the application and project documentation. It creates 11 tables, 14 foreign keys and fictional records.
3. Open CMD in the repository folder containing `app.py`. Use Python 3.10+ and run:

~~~bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
set DB_NAME=internship_portal_demo
python app.py
~~~

Open http://127.0.0.1:5000. Register a student using the demo department. Open **Organizations** or record a training entry from the student dashboard.

**Existing upgraded XAMPP project:** use the existing database `internship_management` for DB_NAME and skip the SQL import. The historical `upgrade.sql` is only for the older 10-table college edition on MariaDB. It is already incorporated in the fresh schema.

## Local configuration

Set DB_HOST, DB_USER and DB_PASSWORD in the same terminal if your local database connection differs from the XAMPP defaults. Set SECRET_KEY to a private persistent random value if sessions must survive restarts. For the optional analytics view, set PORTAL_ADMIN_PASSWORD privately before starting Flask and open /admin/login.

To test company actions, register a fictional company and publish a demo opportunity. For the included demo organization or academic supervisor, run `python reset_password.py` in the configured terminal and choose a local password for the matching fixture email in setup.sql.

## Verification status

The original local pilot demonstrated registration, login, application submission, browsing organizations and saving a self-reported training record. Company review, supervisor assignment, evaluation and admin analytics still need an end-to-end run. The repository is intended for local demonstration. Public hosting requires further access-control, deployment and privacy review.

