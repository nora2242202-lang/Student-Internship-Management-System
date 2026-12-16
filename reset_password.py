from app import get_db_connection
from werkzeug.security import generate_password_hash
from getpass import getpass
role=input('Role (student/company/supervisor): ').strip().lower()
if role not in ('student','company','supervisor'): raise SystemExit('Invalid role')
email=input('Existing account email: ').strip()
p=getpass('New password (8+ characters): ')
if len(p)<8: raise SystemExit('Password too short')
db=get_db_connection(); c=db.cursor()
try:
 c.execute(f'UPDATE {role.title()} SET password=%s WHERE email=%s',(generate_password_hash(p),email)); db.commit(); print('Updated accounts:',c.rowcount)
finally:
 c.close(); db.close()
