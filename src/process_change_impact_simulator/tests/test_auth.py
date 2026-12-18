from process_simulator.auth_service import create_user, update_account
from process_simulator.database import connect
import pytest

def login(app, name):
    c=app.test_client()
    assert c.post('/login',data={'username':name,'password':'test-password'}).status_code==302
    return c

def test_unauthenticated(app):
    assert app.test_client().get('/api/processes').status_code==401

def test_roles_and_ownership(app,client):
    path=app.config['DATABASE_PATH']
    a=create_user(path,'analyst','a@example.test','test-password','analyst',1)
    b=create_user(path,'manager','m@example.test','test-password','manager',1)
    analyst=login(app,'analyst'); manager=login(app,'manager')
    pid=analyst.post('/api/processes',json={'name':'Owned'}).get_json()['id']
    other=client.post('/api/processes',json={'name':'Other'}).get_json()['id']
    assert analyst.get(f'/api/processes/{other}').status_code==403
    assert manager.get(f'/api/processes/{pid}').status_code==200
    assert manager.delete(f'/api/processes/{pid}').status_code==403
    assert analyst.get('/admin/users').status_code==403
    update_account(path,1,a,'analyst',0)
    assert analyst.get('/api/processes').status_code==401
    with pytest.raises(ValueError): update_account(path,1,1,'manager',1)
    with connect(path) as db:
        assert db.execute('SELECT password_hash FROM users WHERE id=?',(b,)).fetchone()[0]!='test-password'

def test_import_ownership(app,client):
    path=app.config['DATABASE_PATH']
    uid=create_user(path,'importer','i@example.test','test-password','analyst',1)
    c=login(app,'importer')
    result=c.post('/api/import',json={'process':{'name':'Imported'},'activities':[{'key':'a','name':'A'}],'dependencies':[]})
    assert result.status_code==201
    assert result.get_json()['process']['created_by_user_id']==uid
