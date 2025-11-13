# Usage

## Create the first admin user

Start a Python shell:

```
python
```

Then:

```
from facebookbot.facebookbot.init_db import init, create_admin
init()
create_admin(name="Admin", email="admin@example.com", password="adminpass")
```

## Create a client and link to a client user

Log in as admin at `/login`. Open Clients page. Either create a new client user by filling the New User fields, or provide the existing client user email and leave New User fields empty.

## Add groups, campaigns, templates

Use the Groups, Campaigns, and Post Templates pages to create records. Assign groups to campaigns in Campaigns page.

## Today’s Plan generation

The plan includes each active campaign with assigned active groups, limited by a weekly cap. A caption is chosen randomly from the client’s templates, with a fallback when none exist.