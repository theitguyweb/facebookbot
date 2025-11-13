import os
from datetime import date, datetime
from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .settings import SECRET_KEY
from .database import engine, Base, get_db
from .models import User, Client, Group, Campaign, CampaignGroup, PostTemplate, PostLog
from .auth import verify_password, create_user, find_user_by_email, require_login, current_user
from .suggestion import get_suggested_posts

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)
static_dir = os.path.join(os.path.dirname(__file__), "static")
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)
Base.metadata.create_all(bind=engine)

@app.get("/")
def root(request: Request, db: Session = Depends(get_db)):
    u = current_user(db, request)
    if not u:
        return RedirectResponse(url="/login")
    if u.role == "ADMIN":
        return RedirectResponse(url="/admin/dashboard")
    return RedirectResponse(url="/client/dashboard")

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    email = form.get("email")
    password = form.get("password")
    u = find_user_by_email(db, email)
    if not u or not verify_password(password, u.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
    request.session["user_id"] = u.id
    request.session["role"] = u.role
    if u.role == "ADMIN":
        return RedirectResponse(url="/admin/dashboard", status_code=302)
    return RedirectResponse(url="/client/dashboard", status_code=302)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login")

@app.get("/admin/dashboard")
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    total_clients = db.query(Client).count()
    active_campaigns = db.query(Campaign).filter(Campaign.status == "active").count()
    week_start = date.today()
    posts_week = db.query(PostLog).filter(PostLog.date_posted >= week_start).count()
    active_groups = db.query(Group).filter(Group.active == True).count()
    return templates.TemplateResponse("admin_dashboard.html", {"request": request, "total_clients": total_clients, "active_campaigns": active_campaigns, "posts_week": posts_week, "active_groups": active_groups})

@app.get("/admin/clients")
def admin_clients(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    items = db.query(Client).all()
    return templates.TemplateResponse("admin_clients.html", {"request": request, "items": items})

@app.post("/admin/clients/create")
async def admin_clients_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    business_name = form.get("business_name")
    contact_name = form.get("contact_name")
    contact_email = form.get("contact_email")
    phone = form.get("phone")
    notes = form.get("notes")
    new_user_name = form.get("new_user_name")
    new_user_email = form.get("new_user_email")
    new_user_password = form.get("new_user_password")
    user = None
    if new_user_email and new_user_password and new_user_name:
        user = create_user(db, new_user_name, new_user_email, new_user_password, "CLIENT")
    else:
        user = find_user_by_email(db, contact_email)
        if not user:
            return templates.TemplateResponse("admin_clients.html", {"request": request, "items": db.query(Client).all(), "error": "Provide client user or create new"})
    c = Client(business_name=business_name, contact_name=contact_name, contact_email=contact_email, phone=phone, notes=notes, user_id=user.id)
    db.add(c)
    db.commit()
    return RedirectResponse(url="/admin/clients", status_code=302)

@app.post("/admin/clients/{client_id}/delete")
def admin_clients_delete(client_id: int, db: Session = Depends(get_db)):
    c = db.get(Client, client_id)
    if c:
        db.delete(c)
        db.commit()
    return RedirectResponse(url="/admin/clients", status_code=302)

@app.get("/admin/groups")
def admin_groups(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    items = db.query(Group).all()
    return templates.TemplateResponse("admin_groups.html", {"request": request, "items": items})

@app.post("/admin/groups/create")
async def admin_groups_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    name = form.get("name")
    url = form.get("url")
    niche = form.get("niche")
    active = form.get("active") == "on"
    g = Group(name=name, url=url, niche=niche, active=active)
    db.add(g)
    db.commit()
    return RedirectResponse(url="/admin/groups", status_code=302)

@app.post("/admin/groups/{group_id}/toggle")
def admin_groups_toggle(group_id: int, db: Session = Depends(get_db)):
    g = db.get(Group, group_id)
    if g:
        g.active = not g.active
        db.commit()
    return RedirectResponse(url="/admin/groups", status_code=302)

@app.post("/admin/groups/{group_id}/delete")
def admin_groups_delete(group_id: int, db: Session = Depends(get_db)):
    g = db.get(Group, group_id)
    if g:
        db.delete(g)
        db.commit()
    return RedirectResponse(url="/admin/groups", status_code=302)

@app.get("/admin/campaigns")
def admin_campaigns(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    items = db.query(Campaign).all()
    clients = db.query(Client).all()
    groups = db.query(Group).filter(Group.active == True).all()
    links = db.query(CampaignGroup).all()
    return templates.TemplateResponse("admin_campaigns.html", {"request": request, "items": items, "clients": clients, "groups": groups, "links": links})

@app.post("/admin/campaigns/create")
async def admin_campaigns_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    client_id = int(form.get("client_id"))
    name = form.get("name")
    description = form.get("description")
    start_date = form.get("start_date")
    end_date = form.get("end_date")
    status = form.get("status")
    s = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    e = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None
    c = Campaign(client_id=client_id, name=name, description=description, start_date=s, end_date=e, status=status)
    db.add(c)
    db.commit()
    return RedirectResponse(url="/admin/campaigns", status_code=302)

@app.post("/admin/campaigns/{campaign_id}/delete")
def admin_campaigns_delete(campaign_id: int, db: Session = Depends(get_db)):
    c = db.get(Campaign, campaign_id)
    if c:
        db.delete(c)
        db.commit()
    return RedirectResponse(url="/admin/campaigns", status_code=302)

@app.post("/admin/campaigns/{campaign_id}/assign_groups")
async def admin_campaigns_assign_groups(campaign_id: int, request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    values = form.getlist("group_ids")
    db.query(CampaignGroup).filter(CampaignGroup.campaign_id == campaign_id).delete()
    for gid in values:
        db.add(CampaignGroup(campaign_id=campaign_id, group_id=int(gid)))
    db.commit()
    return RedirectResponse(url="/admin/campaigns", status_code=302)

@app.get("/admin/templates")
def admin_templates(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    items = db.query(PostTemplate).all()
    clients = db.query(Client).all()
    return templates.TemplateResponse("admin_templates.html", {"request": request, "items": items, "clients": clients})

@app.post("/admin/templates/create")
async def admin_templates_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    client_id = int(form.get("client_id"))
    title = form.get("title")
    caption_text = form.get("caption_text")
    image_url = form.get("image_url")
    tags = form.get("tags")
    t = PostTemplate(client_id=client_id, title=title, caption_text=caption_text, image_url=image_url, tags=tags)
    db.add(t)
    db.commit()
    return RedirectResponse(url="/admin/templates", status_code=302)

@app.post("/admin/templates/{template_id}/delete")
def admin_templates_delete(template_id: int, db: Session = Depends(get_db)):
    t = db.query(PostTemplate).get(template_id)
    if t:
        db.delete(t)
        db.commit()
    return RedirectResponse(url="/admin/templates", status_code=302)

@app.get("/admin/postlogs")
def admin_postlogs(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "ADMIN":
        return RedirectResponse(url="/client/dashboard")
    items = db.query(PostLog).order_by(PostLog.date_posted.desc()).all()
    clients = db.query(Client).all()
    campaigns = db.query(Campaign).all()
    groups = db.query(Group).all()
    return templates.TemplateResponse("admin_postlogs.html", {"request": request, "items": items, "clients": clients, "campaigns": campaigns, "groups": groups})

@app.get("/client/dashboard")
def client_dashboard(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return r
    u = db.get(User, request.session.get("user_id"))
    if u.role != "CLIENT":
        return RedirectResponse(url="/admin/dashboard")
    c = db.query(Client).filter(Client.user_id == u.id).first()
    active_campaigns = db.query(Campaign).filter(Campaign.client_id == c.id, Campaign.status == "active").count()
    group_links = db.query(CampaignGroup).join(Campaign, CampaignGroup.campaign_id == Campaign.id).filter(Campaign.client_id == c.id).count()
    week_start = date.today()
    posts_week = db.query(PostLog).filter(PostLog.client_id == c.id, PostLog.date_posted >= week_start).count()
    suggestions = get_suggested_posts(db, c.id, date.today())
    today_str = date.today().strftime("%Y-%m-%d")
    return templates.TemplateResponse("client_dashboard.html", {"request": request, "active_campaigns": active_campaigns, "groups_assigned": group_links, "posts_week": posts_week, "suggestions": suggestions, "client": c, "today_str": today_str})

@app.post("/client/postlog/create")
async def client_postlog_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    u_id = request.session.get("user_id")
    u = db.get(User, u_id)
    c = db.query(Client).filter(Client.user_id == u.id).first()
    group_id = int(form.get("group_id"))
    campaign_id = int(form.get("campaign_id"))
    date_posted = form.get("date_posted")
    caption_used = form.get("caption_used")
    proof_link = form.get("proof_link")
    notes = form.get("notes")
    status = form.get("status")
    d = datetime.strptime(date_posted, "%Y-%m-%d").date() if date_posted else date.today()
    pl = PostLog(client_id=c.id, campaign_id=campaign_id, group_id=group_id, date_posted=d, caption_used=caption_used, proof_link=proof_link, notes=notes, status=status)
    db.add(pl)
    db.commit()
    return RedirectResponse(url="/client/dashboard", status_code=302)

@app.get("/api/client/{client_id}/posts/today")
def api_client_posts_today(client_id: int, request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return RedirectResponse(url="/login")
    u = db.get(User, request.session.get("user_id"))
    if u.role == "CLIENT":
        c = db.query(Client).filter(Client.user_id == u.id).first()
        if c.id != client_id:
            return JSONResponse(status_code=403, content={"detail": "Forbidden"})
    items = get_suggested_posts(db, client_id, date.today())
    return items

@app.post("/api/postlog")
async def api_postlog(request: Request, db: Session = Depends(get_db)):
    r = require_login(request)
    if r:
        return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    data = await request.json()
    client_id = data.get("client_id")
    campaign_id = data.get("campaign_id")
    group_id = data.get("group_id")
    date_posted = data.get("date_posted")
    caption_used = data.get("caption_used")
    proof_link = data.get("proof_link")
    notes = data.get("notes")
    status = data.get("status")
    d = datetime.strptime(date_posted, "%Y-%m-%d").date() if date_posted else date.today()
    pl = PostLog(client_id=client_id, campaign_id=campaign_id, group_id=group_id, date_posted=d, caption_used=caption_used, proof_link=proof_link, notes=notes, status=status)
    db.add(pl)
    db.commit()
    return {"success": True, "id": pl.id}