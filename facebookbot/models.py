from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Date
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    client = relationship("Client", back_populates="user", uselist=False)

class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True)
    business_name = Column(String(255), nullable=False)
    contact_name = Column(String(100), nullable=False)
    contact_email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="client")
    campaigns = relationship("Campaign", back_populates="client", cascade="all, delete-orphan")
    post_templates = relationship("PostTemplate", back_populates="client", cascade="all, delete-orphan")
    post_logs = relationship("PostLog", back_populates="client", cascade="all, delete-orphan")

class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    niche = Column(String(100), nullable=True)
    active = Column(Boolean, default=True)
    campaign_links = relationship("CampaignGroup", back_populates="group", cascade="all, delete-orphan")

class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    status = Column(String(20), nullable=False)
    client = relationship("Client", back_populates="campaigns")
    groups = relationship("CampaignGroup", back_populates="campaign", cascade="all, delete-orphan")
    post_logs = relationship("PostLog", back_populates="campaign")

class CampaignGroup(Base):
    __tablename__ = "campaign_groups"
    id = Column(Integer, primary_key=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    campaign = relationship("Campaign", back_populates="groups")
    group = relationship("Group", back_populates="campaign_links")

class PostTemplate(Base):
    __tablename__ = "post_templates"
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    title = Column(String(255), nullable=False)
    caption_text = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=True)
    tags = Column(String(255), nullable=True)
    client = relationship("Client", back_populates="post_templates")

class PostLog(Base):
    __tablename__ = "post_logs"
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    date_posted = Column(Date, nullable=False)
    caption_used = Column(Text, nullable=True)
    proof_link = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String(20), nullable=False)
    client = relationship("Client", back_populates="post_logs")
    campaign = relationship("Campaign", back_populates="post_logs")
    group = relationship("Group")