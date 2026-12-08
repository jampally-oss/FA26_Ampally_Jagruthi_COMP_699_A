from flask import current_app, session, g
from process_simulator.database import connect
from process_simulator import repository as repo

def current_user():
    if 'account' not in g:
        with connect(current_app.config['DATABASE_PATH']) as db:
            row=db.execute('SELECT id,username,email,role,is_active,session_version FROM users WHERE id=?',(session.get('user_id'),)).fetchone()
        g.account=dict(row) if row and row['is_active'] and row['session_version']==session.get('session_version') else None
        if not g.account and 'user_id' in session: session.clear()
    return g.account

def visible_processes(path):
    user=current_user()
    return [p for p in repo.list_processes(path) if user and (user['role']!='analyst' or p['created_by_user_id']==user['id'])]
