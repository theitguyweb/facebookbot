import os

SECRET_KEY = os.getenv("FACEBOOKBOT_SECRET_KEY", "change-me")
MAX_POSTS_PER_WEEK = int(os.getenv("FACEBOOKBOT_MAX_POSTS_PER_WEEK", "2"))