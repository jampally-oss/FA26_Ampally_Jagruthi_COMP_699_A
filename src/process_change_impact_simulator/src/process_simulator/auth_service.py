from werkzeug.security import generate_password_hash, check_password_hash
from process_simulator.database import connect

ROLES = {'admin', 'analyst', 'manager'}

def create_user(path, username, email, password, role='analyst', actor_id=None):
    if role not in ROLES or not username.strip() or not email.strip() or len(password) < 8:
        raise ValueError('Username, email, valid role and password of at least 8 characters required.')
    hashed = generate_password_hash(password)
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        if actor_id is None:
            if role != 'admin' or db.execute('SELECT id FROM users LIMIT 1').fetchone():
                raise PermissionError('Initial setup is already complete.')
        else:
            actor = db.execute("SELECT id FROM users WHERE id=? AND role='admin' AND is_active=1", (actor_id,)).fetchone()
            if not actor:
                raise PermissionError('Administrator required.')
        uid = db.execute('INSERT INTO users(username,email,password_hash,role) VALUES(?,?,?,?)', (username.strip(),email.strip(),hashed,role)).lastrowid
        db.execute('INSERT INTO audit_logs(user_id,action,details) VALUES(?,?,?)',(actor_id or uid,'create_user',str(uid)))
        return uid

def authenticate_user(path, username, password):
    with connect(path) as db:
        row = db.execute('SELECT * FROM users WHERE username=? COLLATE NOCASE',(username.strip(),)).fetchone()
    if not row or not check_password_hash(row['password_hash'],password) or not row['is_active']:
        return None
    return {k:row[k] for k in ('id','username','role','session_version')}

def update_account(path, actor_id, uid, role, active):
    if role not in ROLES or active not in (0,1):
        raise ValueError('Invalid account settings.')
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        if not db.execute("SELECT id FROM users WHERE id=? AND role='admin' AND is_active=1",(actor_id,)).fetchone():
            raise PermissionError('Administrator required.')
        target=db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
        if not target: raise ValueError('User not found.')
        if target['role']=='admin' and target['is_active'] and (role!='admin' or not active):
            if db.execute("SELECT count(*) FROM users WHERE role='admin' AND is_active=1").fetchone()[0] <= 1:
                raise ValueError('The last active administrator cannot be disabled or demoted.')
        db.execute('UPDATE users SET role=?,is_active=?,session_version=session_version+1 WHERE id=?',(role,active,uid))
        db.execute('INSERT INTO audit_logs(user_id,action,details) VALUES(?,?,?)',(actor_id,'update_user',str(uid)))
