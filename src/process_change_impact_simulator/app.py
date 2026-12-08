import sys, secrets, sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
import click
from flask import Flask, jsonify, render_template, request, session, redirect, url_for, abort, flash
from config import Config
from process_simulator.database import initialize_database, connect
from process_simulator.routes import register_routes
from process_simulator.auth_service import create_user, authenticate_user, update_account
from process_simulator.security import current_user, visible_processes

def create_app(test_config=None):
    app=Flask(__name__,template_folder='src/process_simulator/templates',static_folder='src/process_simulator/static')
    app.config.from_object(Config)
    if test_config: app.config.update(test_config)
    initialize_database(app.config['DATABASE_PATH'])
    path=app.config['DATABASE_PATH']
    @app.context_processor
    def context(): return {'current_user':current_user(), 'csrf_token':csrf_token}
    def csrf_token():
        if 'csrf' not in session: session['csrf']=secrets.token_urlsafe(32)
        return session['csrf']
    @app.before_request
    def csrf_check():
        if request.method in ('POST','PUT','PATCH','DELETE') and not app.testing:
            token=request.headers.get('X-CSRF-Token') or request.form.get('csrf_token','')
            if not session.get('csrf') or not secrets.compare_digest(token,session['csrf']): abort(403,description='Invalid CSRF token.')
    @app.get('/api/csrf')
    def csrf_api(): return jsonify(csrf_token=csrf_token())
    @app.cli.command('init-admin')
    @click.option('--username',prompt=True)
    @click.option('--email',prompt=True)
    @click.password_option()
    def init_admin(username,email,password):
        try: create_user(path,username,email,password,'admin')
        except (ValueError,PermissionError,sqlite3.IntegrityError) as exc: raise click.ClickException(str(exc))
        click.echo('Administrator created.')
    @app.route('/login',methods=['GET','POST'])
    def login():
        if request.method=='POST':
            user=authenticate_user(path,request.form.get('username',''),request.form.get('password',''))
            if user:
                session.clear(); session.update(user_id=user['id'],session_version=user['session_version']); return redirect(url_for('dashboard'))
            flash('Invalid username or password.','error')
        return render_template('login.html')
    @app.post('/logout')
    def logout(): session.clear(); return redirect(url_for('login'))
    @app.route('/admin/users',methods=['GET','POST'])
    def users():
        actor=current_user()
        if not actor or actor['role']!='admin': abort(403)
        if request.method=='POST':
            try:
                if request.form.get('uid'):
                    update_account(path,actor['id'],int(request.form['uid']),request.form['role'],int(request.form['active']))
                else: create_user(path,request.form['username'],request.form['email'],request.form['password'],request.form['role'],actor['id'])
                flash('Account saved.','success')
            except (ValueError,PermissionError,sqlite3.IntegrityError) as exc: flash(str(exc),'error')
            return redirect(url_for('users'))
        with connect(path) as db: accounts=[dict(r) for r in db.execute('SELECT id,username,email,role,is_active FROM users')]
        return render_template('users.html',accounts=accounts)
    register_routes(app)
    @app.get('/')
    def dashboard():
        if not current_user(): return redirect(url_for('login'))
        return render_template('dashboard.html',processes=visible_processes(path))
    @app.errorhandler(400)
    @app.errorhandler(401)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(409)
    def handle_error(error):
        if request.path.startswith('/api/') or app.testing: return jsonify(error=error.description),error.code
        return render_template('error.html',message=error.description,status=error.code),error.code
    return app

if __name__=='__main__': create_app().run(host='127.0.0.1',port=5000,debug=False)
