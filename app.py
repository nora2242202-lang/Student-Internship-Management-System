from flask import Flask, render_template, request, redirect, session, abort, flash, url_for
import os, secrets
from datetime import date
from decimal import Decimal, InvalidOperation
from contextlib import contextmanager
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


# ================= DATABASE CONNECTION =================

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "internship_management")
    )


# ================= HOME PAGE =================

@app.route("/")
def home():
    return render_template("index.html")


# ================= STUDENT REGISTRATION =================

@app.route("/register", methods=["GET", "POST"])
def register():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute("SELECT university_id, university_name FROM University ORDER BY university_name")
        universities = cursor.fetchall()
        cursor.execute("SELECT college_id, college_name, university_id FROM College ORDER BY college_name")
        colleges = cursor.fetchall()
        cursor.execute("SELECT department_id, department_name, college_id FROM Department ORDER BY department_name")
        departments = cursor.fetchall()
        choices = dict(universities=universities, colleges=colleges, departments=departments)

        if request.method == "POST":

            first_name = request.form["first_name"].strip()
            last_name = request.form["last_name"].strip()
            email = request.form["email"].strip()
            phone = request.form["phone"].strip()
            password = request.form["password"]
            university_id = request.form.get("university_id", "")
            college_id = request.form.get("college_id", "")
            department_id = request.form.get("department_id", "")

            valid_college = any(str(c["college_id"]) == college_id and str(c["university_id"]) == university_id for c in colleges)
            valid_department = any(str(d["department_id"]) == department_id and str(d["college_id"]) == college_id for d in departments)
            if not (valid_college and valid_department):
                return render_template("register.html", **choices, error="Please select a valid university, college and department.")

            if not first_name or not last_name or not email or len(password) < 8:
                return render_template("register.html", **choices, error="Please complete all required fields; password must be at least 8 characters.")
            hashed_password = generate_password_hash(password)

            try:
                cursor.execute("""
                    INSERT INTO Student
                    (first_name, last_name, email, phone, password, department_id)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    first_name,
                    last_name,
                    email,
                    phone,
                    hashed_password,
                    department_id
                ))

                db.commit()

                return render_template("success.html")

            except mysql.connector.IntegrityError as e:

                if e.errno == 1062:
                    error = "This email is already registered."
                else:
                    error = "Registration failed. Please check your information."

                return render_template(
                    "register.html",
                    **choices,
                    error=error
                )

        return render_template(
            "register.html",
            **choices
        )

    finally:
        cursor.close()
        db.close()


# ================= STUDENT LOGIN =================

@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT student_id, first_name, last_name, email, password
                FROM Student
                WHERE email = %s
            """, (email,))

            student = cursor.fetchone()

            if student and check_password_hash(
                student["password"], password
            ):

                session.clear()
                session["student_id"] = student["student_id"]
                session["student_name"] = (
                    student["first_name"] + " " + student["last_name"]
                )

                return redirect("/dashboard")

            error = "Invalid email or password."

        finally:
            cursor.close()
            db.close()

    return render_template("login.html", error=error)


# ================= INTERNSHIP OPPORTUNITIES =================

@app.route("/internships")
def internships():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                i.internship_id,
                i.internship_title,
                i.description,
                i.available_seats,
                i.start_date,
                i.end_date,
                i.requirements,
                i.status, i.training_field, i.training_type, i.difficulty_level, i.skills_gained, i.learning_outcomes, i.certificate_available, i.is_demo,
                c.company_name,
                c.location
            FROM Internship i
            JOIN Company c
                ON i.company_id = c.company_id
            WHERE i.status = 'Open'
              AND i.available_seats > 0
            ORDER BY i.start_date
        """)

        opportunities = cursor.fetchall()
        q = request.args.get("q", "").strip().lower()
        mode = request.args.get("mode", "")
        opportunities = [i for i in opportunities if (not q or q in " ".join(str(i.get(k) or "") for k in ("internship_title", "company_name", "training_field", "requirements", "skills_gained", "location")).lower()) and (not mode or i.get("training_type") == mode)]

        return render_template(
            "internships.html",
            opportunities=opportunities
        )

    finally:
        cursor.close()
        db.close()


# ================= APPLY FOR INTERNSHIP =================

@app.route("/apply/<int:internship_id>", methods=["POST"])
def apply(internship_id):

    if "student_id" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT internship_id, available_seats, status
            FROM Internship
            WHERE internship_id = %s
        """, (internship_id,))

        internship = cursor.fetchone()

        if not internship:
            return "<h2>Internship not found.</h2>"

        if internship["status"] != "Open" or internship["available_seats"] <= 0:
            return "<h2>This internship is no longer available.</h2>"

        try:
            cursor.execute("""
                INSERT INTO Application
                (student_id, internship_id)
                VALUES (%s, %s)
            """, (
                session["student_id"],
                internship_id
            ))

            db.commit()

            return redirect("/dashboard")

        except mysql.connector.IntegrityError as e:

            if e.errno == 1062:
                return "<h2>You have already applied for this internship.</h2>"

            raise

    finally:
        cursor.close()
        db.close()


# ================= STUDENT DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "student_id" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                a.application_id,
                a.application_date,
                a.status AS application_status,
                i.internship_title,
                i.start_date,
                i.end_date,
                c.company_name,
                t.training_status,
                e.score,
                e.feedback
            FROM Application a
            JOIN Internship i
                ON a.internship_id = i.internship_id
            JOIN Company c
                ON i.company_id = c.company_id
            LEFT JOIN Training t
                ON a.application_id = t.application_id
            LEFT JOIN Evaluation e
                ON t.training_id = e.training_id
            WHERE a.student_id = %s
            ORDER BY a.application_date DESC
        """, (session["student_id"],))

        applications = cursor.fetchall()

        return render_template(
            "dashboard.html",
            student_name=session["student_name"],
            applications=applications
        )

    finally:
        cursor.close()
        db.close()


# ================= LOGOUT =================

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect("/")


# ================= SHARED SECURITY AND DATABASE =================
@app.context_processor
def csrf_context():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    return dict(csrf_token=session['csrf'])

@app.before_request
def protect_forms():
    if request.method == 'POST':
        token = session.get('csrf', '')
        if not token or not secrets.compare_digest(token, request.form.get('csrf_token', '')):
            abort(400)

@contextmanager
def transaction():
    db = get_db_connection()
    cur = db.cursor(dictionary=True)
    try:
        yield cur
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cur.close()
        db.close()

@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.error('Database operation failed: %s', error.errno)
    return render_template('message.html', message='Database operation failed. Please check your input or database connection.'), 400

def require(role):
    if role + '_id' not in session:
        abort(403)
    return session[role + '_id']

def text_field(name):
    return request.form.get(name, '').strip()

@app.route('/company/register', methods=['GET','POST'])
def company_register():
    if request.method == 'POST':
        name, email, password = text_field('company_name'), text_field('email'), request.form.get('password','')
        if not name or not email or len(password)<8:
            flash('Enter a company name, email and password of at least 8 characters.')
        else:
            with transaction() as c:
                c.execute('INSERT INTO Company (company_name,email,password,location,phone,description) VALUES (%s,%s,%s,%s,%s,%s)', (name,email,generate_password_hash(password),text_field('location'),text_field('phone'),text_field('description')))
            return redirect('/company/login')
    return render_template('company_register.html')

@app.route('/<role>/login', methods=['GET','POST'])
def role_login(role):
    if role not in ('company','supervisor'): abort(404)
    if request.method == 'POST':
        table = {'company':'Company','supervisor':'Supervisor'}[role]
        with transaction() as c:
            c.execute(f'SELECT * FROM {table} WHERE email=%s',(text_field('email'),))
            row=c.fetchone()
        if row and row['password'] != "DISABLED_ACCOUNT" and check_password_hash(row['password'],request.form.get('password','')):
            session.clear(); session[role+'_id']=row[role+'_id']
            return redirect('/'+role+'/dashboard')
        flash('Invalid email or password. Legacy test accounts may need a password reset.')
    return render_template('role_login.html',role=role)

@app.route('/company/dashboard')
def company_dashboard():
    cid=require('company')
    with transaction() as c:
        c.execute('SELECT * FROM Internship WHERE company_id=%s',(cid,)); opportunities=c.fetchall()
        c.execute("SELECT a.*, i.internship_title, s.first_name,s.last_name,t.training_id,t.training_status FROM Application a JOIN Internship i ON i.internship_id=a.internship_id JOIN Student s ON s.student_id=a.student_id LEFT JOIN Training t ON t.application_id=a.application_id WHERE i.company_id=%s ORDER BY a.application_id DESC",(cid,)); applications=c.fetchall()
        c.execute('SELECT company_name,location,description FROM Company WHERE company_id=%s',(cid,)); profile=c.fetchone()
    return render_template('company_dashboard.html',opportunities=opportunities,applications=applications,profile=profile)

@app.post('/company/opportunity')
def company_opportunity():
    cid=require('company')
    try:
        seats=int(text_field('available_seats')); start=date.fromisoformat(text_field('start_date')); end=date.fromisoformat(text_field('end_date'))
        if seats<1 or end<start or not text_field('internship_title'): raise ValueError()
    except ValueError:
        flash('Enter a title, positive seats and valid dates.'); return redirect('/company/dashboard')
    with transaction() as c:
        c.execute('INSERT INTO Internship (company_id,internship_title,description,available_seats,start_date,end_date,requirements,status,training_field,training_type,difficulty_level,skills_gained,learning_outcomes,certificate_available,is_demo) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',(cid,text_field('internship_title'),text_field('description'),seats,start,end,text_field('requirements'),'Open',*extra_fields(),1 if request.form.get('is_demo') else 0))
    return redirect('/company/dashboard')

@app.post('/company/application/<int:aid>/<decision>')
def company_decision(aid,decision):
    cid=require('company')
    if decision not in ('Accepted','Rejected'): abort(400)
    with transaction() as c:
        c.execute('SELECT a.status AS application_status,i.* FROM Application a JOIN Internship i ON i.internship_id=a.internship_id WHERE a.application_id=%s AND i.company_id=%s FOR UPDATE',(aid,cid)); row=c.fetchone()
        if not row: abort(404)
        if row['application_status']!='Pending': abort(409)
        if decision=='Accepted':
            if row['status']!='Open' or row['available_seats']<=0:
                flash('No available seats.'); return redirect('/company/dashboard')
            c.execute('UPDATE Internship SET available_seats=available_seats-1 WHERE internship_id=%s',(row['internship_id'],))
        c.execute('UPDATE Application SET status=%s WHERE application_id=%s',(decision,aid))
    return redirect('/company/dashboard')

@app.route('/company/training/<int:aid>',methods=['GET','POST'])
def company_training(aid):
    cid=require('company')
    with transaction() as c:
        c.execute("SELECT a.status,i.start_date,i.end_date,col.university_id FROM Application a JOIN Internship i ON i.internship_id=a.internship_id JOIN Student s ON s.student_id=a.student_id JOIN Department d ON d.department_id=s.department_id JOIN College col ON col.college_id=d.college_id WHERE a.application_id=%s AND i.company_id=%s FOR UPDATE",(aid,cid)); row=c.fetchone()
        if not row or row['status']!='Accepted': abort(403)
        c.execute('SELECT supervisor_id,supervisor_name FROM Supervisor WHERE company_id=%s AND university_id IS NULL',(cid,)); company=c.fetchall()
        c.execute('SELECT supervisor_id,supervisor_name FROM Supervisor WHERE university_id=%s AND company_id IS NULL',(row['university_id'],)); university=c.fetchall()
        if request.method=='POST':
            try:
                cs=int(text_field('company_supervisor_id')) if text_field('company_supervisor_id') else None
                us=int(text_field('university_supervisor_id')) if text_field('university_supervisor_id') else None
                if not (cs or us) or (cs and cs not in [x['supervisor_id'] for x in company]) or (us and us not in [x['supervisor_id'] for x in university]): raise ValueError()
            except ValueError: abort(400)
            c.execute('SELECT training_id FROM Training WHERE application_id=%s',(aid,)); existing=c.fetchone()
            if existing: abort(409)
            c.execute('INSERT INTO Training (application_id,company_supervisor_id,university_supervisor_id,start_date,end_date) VALUES (%s,%s,%s,%s,%s)',(aid,cs,us,row['start_date'],row['end_date']))
            return redirect('/company/dashboard')
    return render_template('training_form.html',company=company,university=university)

@app.route('/supervisor/dashboard')
def supervisor_dashboard():
    sid=require('supervisor')
    with transaction() as c:
        c.execute('SELECT t.*,s.first_name,s.last_name,i.internship_title,e.score,e.feedback FROM Training t JOIN Application a ON a.application_id=t.application_id JOIN Student s ON s.student_id=a.student_id JOIN Internship i ON i.internship_id=a.internship_id LEFT JOIN Evaluation e ON e.training_id=t.training_id WHERE t.company_supervisor_id=%s OR t.university_supervisor_id=%s',(sid,sid)); rows=c.fetchall()
    return render_template('supervisor_dashboard.html',rows=rows)

@app.post('/supervisor/training/<int:tid>')
def supervisor_update(tid):
    sid=require('supervisor')
    status=text_field('training_status')
    if status not in ('Not Started','In Progress','Completed'): abort(400)
    with transaction() as c:
        c.execute('SELECT * FROM Training WHERE training_id=%s AND (company_supervisor_id=%s OR university_supervisor_id=%s) FOR UPDATE',(tid,sid,sid)); row=c.fetchone()
        if not row: abort(403)
        c.execute('UPDATE Training SET training_status=%s WHERE training_id=%s',(status,tid))
        if text_field('score'):
            try:
                score=Decimal(text_field('score'))
                if not score.is_finite() or not 0<=score<=100: raise ValueError()
            except (ValueError,InvalidOperation): abort(400)
            c.execute('INSERT INTO Evaluation (training_id,score,feedback,evaluation_date) VALUES (%s,%s,%s,CURRENT_DATE) ON DUPLICATE KEY UPDATE score=VALUES(score),feedback=VALUES(feedback),evaluation_date=CURRENT_DATE',(tid,score,text_field('feedback')))
    return redirect('/supervisor/dashboard')

# ================= RUN APPLICATION =================

# ================= DISCOVERY AND PREVIOUS TRAINING =================
def extra_fields():
    return tuple(text_field(k) or None for k in ('training_field','training_type','difficulty_level','skills_gained','learning_outcomes','certificate_available'))

@app.get('/companies')
def companies():
    with transaction() as c:
        c.execute("SELECT c.company_id,c.company_name,c.location,c.description, (SELECT COUNT(*) FROM Internship i WHERE i.company_id=c.company_id AND i.status='Open' AND i.available_seats>0) AS open_count FROM Company c ORDER BY c.company_name")
        rows=c.fetchall()
    return render_template('companies.html',rows=rows)

@app.get('/companies/<int:cid>')
def company_profile(cid):
    with transaction() as c:
        c.execute('SELECT company_id,company_name,location,description FROM Company WHERE company_id=%s',(cid,)); profile=c.fetchone()
        if not profile: abort(404)
        c.execute("SELECT * FROM Internship WHERE company_id=%s AND status='Open' AND available_seats>0 ORDER BY start_date",(cid,)); rows=c.fetchall()
    return render_template('company_profile.html',profile=profile,rows=rows)

@app.get('/internships/<int:iid>')
def internship_detail(iid):
    with transaction() as c:
        c.execute('SELECT i.*,c.company_name,c.location FROM Internship i JOIN Company c ON c.company_id=i.company_id WHERE i.internship_id=%s',(iid,)); item=c.fetchone()
    if not item: abort(404)
    return render_template('detail.html',item=item)

@app.get('/compare')
def compare():
    with transaction() as c:
        c.execute("SELECT i.*,c.company_name FROM Internship i JOIN Company c ON c.company_id=i.company_id WHERE i.status='Open' AND i.available_seats>0 ORDER BY i.internship_title"); rows=c.fetchall()
    ids=request.args.getlist('id')[:3]
    selected=[r for r in rows if str(r['internship_id']) in ids]
    return render_template('compare.html',rows=rows,selected=selected)

@app.route('/previous-training',methods=['GET','POST'])
def previous_training():
    sid=require('student')
    with transaction() as c:
        c.execute('SELECT company_id,company_name FROM Company ORDER BY company_name'); companies=c.fetchall()
        if request.method=='POST':
            try:
                cid=int(text_field('company_id')); start=date.fromisoformat(text_field('start_date')); end=date.fromisoformat(text_field('end_date'))
                field=text_field('training_field')
                if cid not in [r['company_id'] for r in companies] or not field or len(field)>150 or not start<=end<=date.today() or not request.form.get('consent'): raise ValueError()
            except ValueError:
                flash('Select an organization, enter a field and valid past dates, and confirm consent.'); return redirect('/previous-training')
            try:
                c.execute('INSERT INTO PreviousTraining (student_id,company_id,training_field,start_date,end_date,skills_gained,description) VALUES (%s,%s,%s,%s,%s,%s,%s)',(sid,cid,field,start,end,text_field('skills_gained'),text_field('description')))
            except mysql.connector.IntegrityError as e:
                if e.errno!=1062: raise
                flash('This training is already recorded.'); return redirect('/previous-training')
            flash('Training recorded as self-reported and unverified.'); return redirect('/previous-training')
        c.execute('SELECT p.*,c.company_name FROM PreviousTraining p JOIN Company c ON c.company_id=p.company_id WHERE p.student_id=%s ORDER BY p.start_date DESC',(sid,)); rows=c.fetchall()
    return render_template('previous.html',companies=companies,rows=rows)

@app.post('/previous-training/<int:pid>/delete')
def previous_delete(pid):
    sid=require('student')
    with transaction() as c:
        c.execute('DELETE FROM PreviousTraining WHERE previous_training_id=%s AND student_id=%s',(pid,sid))
    return redirect('/previous-training')

@app.post('/company/profile')
def edit_profile():
    cid=require('company')
    with transaction() as c:
        c.execute('UPDATE Company SET description=%s,location=%s WHERE company_id=%s',(text_field('description'),text_field('location'),cid))
    return redirect('/company/dashboard')

@app.route('/company/opportunity/<int:iid>/edit',methods=['GET','POST'])
def edit_opportunity(iid):
    cid=require('company')
    with transaction() as c:
        c.execute('SELECT * FROM Internship WHERE internship_id=%s AND company_id=%s',(iid,cid)); item=c.fetchone()
        if not item: abort(404)
        if request.method=='POST':
            try:
                seats=int(text_field('available_seats')); start=date.fromisoformat(text_field('start_date')); end=date.fromisoformat(text_field('end_date')); status=text_field('status')
                if seats<0 or end<start or not text_field('internship_title') or status not in ('Open','Closed'): raise ValueError()
            except ValueError: abort(400)
            c.execute('UPDATE Internship SET internship_title=%s,description=%s,requirements=%s,available_seats=%s,start_date=%s,end_date=%s,status=%s,training_field=%s,training_type=%s,difficulty_level=%s,skills_gained=%s,learning_outcomes=%s,certificate_available=%s,is_demo=%s WHERE internship_id=%s AND company_id=%s',(text_field('internship_title'),text_field('description'),text_field('requirements'),seats,start,end,status,*extra_fields(),1 if request.form.get('is_demo') else 0,iid,cid))
            return redirect('/company/dashboard')
    return render_template('edit_opportunity.html',item=item)

@app.route('/admin/login',methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        secret=os.environ.get('PORTAL_ADMIN_PASSWORD','')
        if secret and secrets.compare_digest(secret,request.form.get('password','')):
            session.clear(); session['admin_id']=1; return redirect('/admin')
        flash('Invalid password or administrator not configured.')
    return render_template('admin_login.html')

@app.get('/admin')
def admin_dashboard():
    require('admin')
    with transaction() as c:
        c.execute('SELECT (SELECT COUNT(*) FROM Student) AS students,(SELECT COUNT(*) FROM Company) AS organizations,(SELECT COUNT(*) FROM PreviousTraining) AS records,(SELECT COUNT(*) FROM Application) AS applications'); totals=c.fetchone()
        c.execute('SELECT c.company_name,COUNT(p.previous_training_id) AS total,COUNT(DISTINCT p.student_id) AS students FROM Company c LEFT JOIN PreviousTraining p ON p.company_id=c.company_id GROUP BY c.company_id,c.company_name ORDER BY total DESC'); rows=c.fetchall()
        c.execute('SELECT training_field,COUNT(*) AS total FROM PreviousTraining GROUP BY training_field ORDER BY total DESC'); fields=c.fetchall()
    return render_template('admin.html',totals=totals,rows=rows,fields=fields)

if __name__ == "__main__":
    app.run(debug=False)