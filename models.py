from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime


db = SQLAlchemy()



# =====================
# User Table
# =====================

class User(db.Model, UserMixin):

    id = db.Column(
        db.Integer,
        primary_key=True
    )


    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )


    password = db.Column(
        db.String(200),
        nullable=False
    )


    # One user -> many chat sessions

    chats = db.relationship(
        "ChatSession",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )





# =====================
# Chat Session Table
# =====================

class ChatSession(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )


    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )


    title = db.Column(
        db.String(200),
        default="New Chat"
    )


    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )



    # One session -> many messages

    messages = db.relationship(
        "ChatMessage",
        backref="chat_session",
        lazy=True,
        cascade="all, delete-orphan"
    )







# =====================
# Chat Message Table
# =====================

class ChatMessage(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )


    session_id = db.Column(
        db.Integer,
        db.ForeignKey("chat_session.id"),
        nullable=False
    )


    role = db.Column(
        db.String(20),
        nullable=False
    )


    message = db.Column(
        db.Text,
        nullable=False
    )


    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )