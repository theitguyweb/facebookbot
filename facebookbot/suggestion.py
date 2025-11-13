import random
from datetime import date, timedelta
from .models import Campaign, CampaignGroup, Group, PostTemplate, PostLog
from .settings import MAX_POSTS_PER_WEEK

def get_suggested_posts(db, client_id: int, today: date):
    items = []
    campaigns = db.query(Campaign).filter(Campaign.client_id == client_id, Campaign.status == "active").all()
    for c in campaigns:
        if c.start_date and c.start_date > today:
            continue
        if c.end_date and c.end_date < today:
            continue
        links = db.query(CampaignGroup).filter(CampaignGroup.campaign_id == c.id).all()
        group_ids = [l.group_id for l in links]
        groups = db.query(Group).filter(Group.id.in_(group_ids), Group.active == True).all()
        templates = db.query(PostTemplate).filter(PostTemplate.client_id == client_id).all()
        caption = None
        if templates:
            t = random.choice(templates)
            caption = t.caption_text
        else:
            caption = "Promotion post"
        week_ago = today - timedelta(days=7)
        for g in groups:
            count = db.query(PostLog).filter(PostLog.client_id == client_id, PostLog.campaign_id == c.id, PostLog.group_id == g.id, PostLog.date_posted >= week_ago, PostLog.date_posted <= today).count()
            if count < MAX_POSTS_PER_WEEK:
                items.append({"campaign_id": c.id, "campaign_name": c.name, "group_id": g.id, "group_name": g.name, "group_url": g.url, "caption": caption})
    return items