import os, ssl, secrets, hashlib, time, re
from decimal import Decimal
from contextlib import asynccontextmanager, contextmanager
from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from psycopg import connect
from psycopg.rows import dict_row
from ldap3 import Server, Connection, Tls, SUBTREE
from ldap3.utils.conv import escape_filter_chars

ROLES = ['IT_ADMIN','DEVELOPER','COMMERCIAL','PRODUCTION','LOGISTICS','FINANCE','MANAGEMENT','EMPLOYEE']
BASE='DC=menara,DC=local'
COOKIE='menara_session'
@contextmanager
def db():
    with connect(os.environ['DATABASE_URL'], row_factory=dict_row) as c: yield c

def audit(c,user,action,detail=''):
    c.execute('INSERT INTO audit(actor,action,detail) VALUES (%s,%s,%s)',(user,action,detail))

@asynccontextmanager
async def lifespan(app):
    with db() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS products(id serial PRIMARY KEY,name text UNIQUE,price numeric(12,2) CHECK(price>0),stock integer NOT NULL DEFAULT 0 CHECK(stock>=0));
        CREATE TABLE IF NOT EXISTS orders(id serial PRIMARY KEY,customer text NOT NULL,product_id int REFERENCES products,quantity int CHECK(quantity>0),total numeric(14,2),status text NOT NULL DEFAULT 'pending',reason text,created timestamptz DEFAULT now());
        CREATE TABLE IF NOT EXISTS invoices(id serial PRIMARY KEY,order_id int UNIQUE REFERENCES orders,amount numeric(14,2),paid boolean DEFAULT false);
        CREATE TABLE IF NOT EXISTS sessions(token text PRIMARY KEY,username text,roles text[],expires timestamptz);
        CREATE TABLE IF NOT EXISTS audit(id bigserial PRIMARY KEY,actor text,action text,detail text,created timestamptz DEFAULT now());
        CREATE TABLE IF NOT EXISTS attempts(client text PRIMARY KEY,count int,until timestamptz);
        INSERT INTO products(name,price,stock) VALUES ('Concrete block',12,0),('Paving stone',18,0),('Concrete pipe',250,0) ON CONFLICT(name) DO NOTHING;''')
        c.execute("""ALTER TABLE products ADD COLUMN IF NOT EXISTS category text NOT NULL DEFAULT 'Construction';
        ALTER TABLE orders ADD COLUMN IF NOT EXISTS checkout_ref text;
        ALTER TABLE invoices ADD COLUMN IF NOT EXISTS paid_at timestamptz;
        ALTER TABLE invoices ADD COLUMN IF NOT EXISTS payment_ref text;
        CREATE TABLE IF NOT EXISTS stock_movements(id bigserial PRIMARY KEY,product_id int REFERENCES products,order_id int REFERENCES orders,delta int NOT NULL,actor text NOT NULL,reason text NOT NULL,created timestamptz DEFAULT now());
        CREATE TABLE IF NOT EXISTS announcements(id bigserial PRIMARY KEY,title text NOT NULL,body text NOT NULL,actor text NOT NULL,created timestamptz DEFAULT now());
        CREATE TABLE IF NOT EXISTS tasks(id bigserial PRIMARY KEY,username text NOT NULL,title text NOT NULL,done boolean NOT NULL DEFAULT false,created timestamptz DEFAULT now());""")
    yield
app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def identity(req:Request):
    t=req.cookies.get(COOKIE)
    if not t: raise HTTPException(401,'Login required')
    with db() as c: u=c.execute('SELECT username,roles FROM sessions WHERE token=%s AND expires>now()', (digest(t),)).fetchone()
    if not u: raise HTTPException(401,'Session expired')
    return u

def guard(*roles):
    def check(u=Depends(identity)):
        if not set(roles).intersection(u['roles']): raise HTTPException(403,'Access denied')
        return u
    return check

@app.middleware('http')
async def csrf(req,call_next):
    if req.method not in ('GET','HEAD','OPTIONS'):
        if req.headers.get('origin') != (os.environ['SHOP_ORIGIN'] if req.url.path == '/api/shop/orders' else os.environ['APP_ORIGIN']) or req.headers.get('x-menara-request')!='1':
            return Response('Invalid request origin',403)
    r=await call_next(req); r.headers['Cache-Control']='no-store'; r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Frame-Options']='DENY'; return r

class Login(BaseModel):
    username:str=Field(min_length=1,max_length=64)
    password:str=Field(min_length=1,max_length=256)

def ad_login(username,password):
    host='dc-menara.menara.local'
    tls=Tls(validate=ssl.CERT_REQUIRED,ca_certs_file='/certs/dc-menara.crt',valid_names=[host])
    server=Server(host,port=636,use_ssl=True,tls=tls,connect_timeout=5)
    with Connection(server,user=username+'@menara.local',password=password,receive_timeout=8,auto_bind=True) as conn:
        conn.search(BASE,'(&(objectClass=user)(sAMAccountName='+escape_filter_chars(username)+'))',SUBTREE,attributes=['distinguishedName'])
        if len(conn.entries)!=1: return []
        dn=escape_filter_chars(conn.entries[0].entry_dn)
        conn.search('OU=MENARA-Groups,'+BASE,'(&(objectClass=group)(member:1.2.840.113556.1.4.1941:='+dn+'))',SUBTREE,attributes=['cn'])
        names={str(e.cn).upper() for e in conn.entries}
        return [r for r in ROLES if 'GG_MENARA_'+r in names]

@app.post('/api/auth/login')
def login(data:Login,req:Request,res:Response):
    name=data.username.lower().strip(); client=req.client.host
    if not re.fullmatch(r'[a-z0-9_.-]+',name): raise HTTPException(401,'Invalid credentials')
    with db() as c:
        a=c.execute("INSERT INTO attempts VALUES (%s,1,now()+interval '5 minutes') ON CONFLICT(client) DO UPDATE SET count=CASE WHEN attempts.until<now() THEN 1 ELSE attempts.count+1 END,until=CASE WHEN attempts.until<now() THEN now()+interval '5 minutes' ELSE attempts.until END RETURNING count",(client,)).fetchone()
    if a['count']>10: raise HTTPException(429,'Try again later')
    try: roles=ad_login(name,data.password)
    except Exception: roles=[]
    if not roles:
        with db() as c: audit(c,name,'login_failed')
        raise HTTPException(401,'Login failed or no assigned ERP role')
    token=secrets.token_urlsafe(32)
    with db() as c:
        c.execute("INSERT INTO sessions VALUES (%s,%s,%s,now()+interval '1 hour')",(digest(token),name,roles)); audit(c,name,'login')
    res.set_cookie(COOKIE,token,httponly=True,secure=True,samesite='strict',max_age=3600)
    return {'username':name,'roles':roles}
@app.post('/api/auth/logout')
def logout(req:Request,res:Response,u=Depends(identity)):
    with db() as c: c.execute('DELETE FROM sessions WHERE token=%s',(digest(req.cookies[COOKIE]),)); audit(c,u['username'],'logout')
    res.delete_cookie(COOKIE,secure=True,httponly=True,samesite='strict'); return {'ok':True}
@app.get('/api/auth/me')
def me(u=Depends(identity)): return u
@app.get('/api/products')
def products():
    with db() as c: return c.execute('SELECT id,name,price,category FROM products ORDER BY id').fetchall()
class CartLine(BaseModel):
    product_id:int
    quantity:int=Field(gt=0,le=10000)
class Checkout(BaseModel):
    customer:str=Field(min_length=1,max_length=120)
    items:list[CartLine]=Field(min_length=1,max_length=30)
@app.post('/api/shop/orders',status_code=201)
def order(o:Checkout):
    ref=secrets.token_urlsafe(18); ids=[]
    if len({i.product_id for i in o.items})!=len(o.items): raise HTTPException(400,'Duplicate product')
    with db() as c:
        for i in o.items:
            p=c.execute('SELECT price FROM products WHERE id=%s',(i.product_id,)).fetchone()
            if not p: raise HTTPException(404,'Product not found')
            row=c.execute('INSERT INTO orders(customer,product_id,quantity,total,checkout_ref) VALUES (%s,%s,%s,%s,%s) RETURNING id',(o.customer,i.product_id,i.quantity,p['price']*i.quantity,ref)).fetchone(); ids.append(row['id']); audit(c,'public','order_created',str(row['id']))
    return {'reference':ref,'orders':ids}
@app.get('/api/shop/track/{ref}')
def track(ref:str):
    with db() as c: rows=c.execute('SELECT o.id,p.name AS product,o.quantity,o.status FROM orders o JOIN products p ON p.id=o.product_id WHERE checkout_ref=%s ORDER BY o.id',(ref,)).fetchall()
    if not rows: raise HTTPException(404,'Reference not found')
    return rows
BUSINESS=('COMMERCIAL','PRODUCTION','LOGISTICS','FINANCE','MANAGEMENT')
@app.get('/api/orders')
def orders(u=Depends(guard(*BUSINESS))):
    with db() as c:
        rows=c.execute('SELECT o.*,p.name AS product FROM orders o JOIN products p ON p.id=o.product_id ORDER BY o.id DESC').fetchall()
    if not set(u['roles']) & {'COMMERCIAL','FINANCE','MANAGEMENT'}:
        for r in rows: r.pop('total',None); r.pop('customer',None)
    for r in rows: r.pop('checkout_ref',None)
    return rows
TRANSITIONS={'confirm':('COMMERCIAL','pending','confirmed'),'reject':('COMMERCIAL','pending','rejected'),'start':('PRODUCTION','confirmed','manufacturing'),'ready':('PRODUCTION','manufacturing','ready'),'ship':('LOGISTICS','ready','shipped'),'deliver':('LOGISTICS','shipped','delivered')}
class Action(BaseModel):
    action:str
    reason:str=Field(default='',max_length=300)
@app.post('/api/orders/{oid}/action')
def transition(oid:int,a:Action,u=Depends(identity)):
    if a.action not in TRANSITIONS: raise HTTPException(400,'Unknown action')
    role,old,new=TRANSITIONS[a.action]
    if role not in u['roles']: raise HTTPException(403,'Access denied')
    if a.action=='reject' and not a.reason.strip(): raise HTTPException(400,'Reason required')
    with db() as c:
        o=c.execute('SELECT * FROM orders WHERE id=%s FOR UPDATE',(oid,)).fetchone()
        if not o or o['status']!=old: raise HTTPException(409,'Invalid order state')
        if a.action=='ready': c.execute('UPDATE products SET stock=stock+%s WHERE id=%s',(o['quantity'],o['product_id']))
        if a.action=='ship':
            if not c.execute('UPDATE products SET stock=stock-%s WHERE id=%s AND stock>=%s RETURNING id',(o['quantity'],o['product_id'],o['quantity'])).fetchone(): raise HTTPException(409,'Insufficient stock')
        if a.action in ('ready','ship'): c.execute('INSERT INTO stock_movements(product_id,order_id,delta,actor,reason) VALUES (%s,%s,%s,%s,%s)',(o['product_id'],oid,o['quantity'] if a.action=='ready' else -o['quantity'],u['username'],a.action))
        c.execute('UPDATE orders SET status=%s,reason=%s WHERE id=%s',(new,a.reason or None,oid)); audit(c,u['username'],a.action,str(oid))
    return {'status':new}
@app.get('/api/inventory')
def stock(u=Depends(guard('LOGISTICS','PRODUCTION','MANAGEMENT'))):
    with db() as c: return c.execute('SELECT * FROM products ORDER BY id').fetchall()
@app.get('/api/invoices')
def invoices(u=Depends(guard('FINANCE','MANAGEMENT'))):
    with db() as c: return c.execute('SELECT * FROM invoices ORDER BY id DESC').fetchall()
@app.post('/api/orders/{oid}/invoice')
def invoice(oid:int,u=Depends(guard('FINANCE'))):
    with db() as c:
        row=c.execute("INSERT INTO invoices(order_id,amount) SELECT id,total FROM orders WHERE id=%s AND status='delivered' ON CONFLICT(order_id) DO NOTHING RETURNING id",(oid,)).fetchone()
        if not row: raise HTTPException(409,'Order not delivered or already invoiced')
        audit(c,u['username'],'invoice',str(oid)); return row
class Payment(BaseModel):
    reference:str=Field(min_length=1,max_length=120)
@app.post('/api/invoices/{iid}/pay')
def pay(iid:int,a:Payment,u=Depends(guard('FINANCE'))):
    with db() as c:
        row=c.execute('UPDATE invoices SET paid=true,paid_at=now(),payment_ref=%s WHERE id=%s AND NOT paid RETURNING order_id',(a.reference,iid,)).fetchone()
        if not row: raise HTTPException(409,'Invoice missing or already paid')
        c.execute("UPDATE orders SET status='completed' WHERE id=%s AND status='delivered'",(row['order_id'],))
        audit(c,u['username'],'payment_recorded',str(iid))
    return {'ok':True}
@app.get('/api/admin/audit')
def logs(u=Depends(guard('IT_ADMIN'))):
    with db() as c: return c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 200').fetchall()
@app.get('/api/admin/sessions')
def sessions(u=Depends(guard('IT_ADMIN'))):
    with db() as c: return c.execute('SELECT DISTINCT username,roles,expires FROM sessions WHERE expires>now() ORDER BY expires DESC').fetchall()
@app.post('/api/admin/revoke/{username}')
def revoke(username:str,u=Depends(guard('IT_ADMIN'))):
    with db() as c: c.execute('DELETE FROM sessions WHERE username=%s',(username,)); audit(c,u['username'],'revoke_sessions',username)
    return {'ok':True}
@app.get('/api/health')
def health(u=Depends(guard('IT_ADMIN','DEVELOPER'))):
    with db() as c: c.execute('SELECT 1')
    return {'api':'online','database':'online','version':'3.0'}
@app.get('/api/management')
def management(u=Depends(guard('MANAGEMENT'))):
    with db() as c: return {'orders':c.execute('SELECT status,count(*) AS count FROM orders GROUP BY status').fetchall(),'payments':c.execute('SELECT paid,count(*) AS count,sum(amount) AS total FROM invoices GROUP BY paid').fetchall()}
@app.get('/api/inventory/movements')
def movements(u=Depends(guard('LOGISTICS','PRODUCTION','MANAGEMENT'))):
    with db() as c: return c.execute('SELECT m.*,p.name AS product FROM stock_movements m JOIN products p ON p.id=m.product_id ORDER BY m.id DESC LIMIT 200').fetchall()
class Adjustment(BaseModel):
    delta:int=Field(ge=-10000,le=10000)
    reason:str=Field(min_length=1,max_length=300)
@app.post('/api/inventory/{pid}/adjust')
def adjust(pid:int,a:Adjustment,u=Depends(guard('LOGISTICS'))):
    if not a.delta: raise HTTPException(400,'Nonzero quantity required')
    with db() as c:
        if not c.execute('UPDATE products SET stock=stock+%s WHERE id=%s AND stock+%s>=0 RETURNING id',(a.delta,pid,a.delta)).fetchone(): raise HTTPException(409,'Invalid stock adjustment')
        c.execute('INSERT INTO stock_movements(product_id,delta,actor,reason) VALUES (%s,%s,%s,%s)',(pid,a.delta,u['username'],a.reason));audit(c,u['username'],'stock_adjust',str(pid))
    return {'ok':True}
@app.get('/api/admin/users')
def users(u=Depends(guard('IT_ADMIN'))):
    with db() as c: return c.execute("SELECT actor AS username,max(created) AS last_login FROM audit WHERE action='login' GROUP BY actor ORDER BY actor").fetchall()
@app.get('/api/employee/announcements')
def announcements(u=Depends(identity)):
    with db() as c: return c.execute('SELECT title,body,actor,created FROM announcements ORDER BY id DESC LIMIT 100').fetchall()
class Announcement(BaseModel):
    title:str=Field(min_length=1,max_length=120)
    body:str=Field(min_length=1,max_length=2000)
@app.post('/api/employee/announcements')
def announce(a:Announcement,u=Depends(guard('MANAGEMENT','IT_ADMIN'))):
    with db() as c: c.execute('INSERT INTO announcements(title,body,actor) VALUES (%s,%s,%s)',(a.title,a.body,u['username']));audit(c,u['username'],'announcement',a.title)
    return {'ok':True}
@app.get('/api/employee/tasks')
def tasks(u=Depends(identity)):
    with db() as c: return c.execute('SELECT id,title,done,created FROM tasks WHERE username=%s ORDER BY id DESC',(u['username'],)).fetchall()
class Task(BaseModel):
    username:str=Field(pattern=r'^[a-z0-9_.-]+$',max_length=64)
    title:str=Field(min_length=1,max_length=200)
@app.post('/api/employee/tasks')
def assign(a:Task,u=Depends(guard('MANAGEMENT'))):
    with db() as c: c.execute('INSERT INTO tasks(username,title) VALUES (%s,%s)',(a.username,a.title));audit(c,u['username'],'task_assigned',a.username)
    return {'ok':True}
@app.post('/api/employee/tasks/{tid}/complete')
def complete(tid:int,u=Depends(identity)):
    with db() as c:
        if not c.execute('UPDATE tasks SET done=true WHERE id=%s AND username=%s AND NOT done RETURNING id',(tid,u['username'])).fetchone(): raise HTTPException(404,'Task not found')
        audit(c,u['username'],'task_completed',str(tid))
    return {'ok':True}
