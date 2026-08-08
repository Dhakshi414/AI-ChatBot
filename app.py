from flask import Flask, render_template, request, jsonify, redirect
from groq import Groq
from dotenv import load_dotenv
from urllib.parse import quote

from flask_login import (
    LoginManager,
    current_user,
    login_user,
    logout_user,
    login_required
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import os
import traceback
import requests

from urllib.parse import quote

from models import db, User, ChatSession, ChatMessage



load_dotenv()



app = Flask(__name__)


app.config["SECRET_KEY"] = "secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chatbot.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False



db.init_app(app)



with app.app_context():

    db.create_all()

    print("Database updated successfully!")





# =========================
# LOGIN SETUP
# =========================

login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "login"



@login_manager.user_loader
def load_user(user_id):

    return User.query.get(int(user_id))





# =========================
# GROQ AI
# =========================

client = Groq(

    api_key=os.getenv("GROQ_API_KEY")

)






# =========================
# HOME
# =========================

@app.route("/")
@login_required
def home():

    return render_template("index.html")






# =========================
# SIGNUP
# =========================

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":


        username = request.form["username"]

        password = request.form["password"]



        existing = User.query.filter_by(
            username=username
        ).first()



        if existing:

            return "User already exists"



        user = User(

            username=username,

            password=generate_password_hash(password)

        )


        db.session.add(user)

        db.session.commit()



        return redirect("/login")



    return render_template("signup.html")







# =========================
# LOGIN
# =========================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":


        username = request.form["username"]

        password = request.form["password"]



        user = User.query.filter_by(
            username=username
        ).first()



        if user and check_password_hash(
            user.password,
            password
        ):


            login_user(user)

            return redirect("/")



        return "Invalid username or password"



    return render_template("login.html")







# =========================
# LOGOUT
# =========================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/login")








# =========================
# CHAT API
# =========================

@app.route("/chat", methods=["POST"])
@login_required
def chat():

    try:

        data = request.json

        message = data["message"]

        # Detect image requests
        image_keywords = [
            "generate image",
            "create image",
            "draw",
            "make image",
            "show image",
            "image of",
            "picture of",
            "photo of"
        ]

        lower_message = message.lower()

        is_image_request = any(
            keyword in lower_message
            for keyword in image_keywords
        )

        chat_id = data.get("chat_id")

        # Create new chat session

        if not chat_id:


            session = ChatSession(

                user_id=current_user.id,

                title=message[:30]

            )


            db.session.add(session)

            db.session.commit()


            chat_id = session.id





        # Save user message

        user_chat = ChatMessage(

            session_id=chat_id,

            role="user",

            message=message

        )


        db.session.add(user_chat)

        db.session.commit()






        # Previous messages

        history = ChatMessage.query.filter_by(

            session_id=chat_id

        ).order_by(

            ChatMessage.timestamp

        ).all()





        messages=[

            {

                "role":"system",

                "content":
                "You are a helpful AI assistant."

            }

        ]





        for msg in history:


            messages.append({

                "role":msg.role,

                "content":msg.message

            })







        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=messages

        )



        reply = response.choices[0].message.content






        # Save AI response

        bot = ChatMessage(

            session_id=chat_id,

            role="assistant",

            message=reply

        )


        db.session.add(bot)

        db.session.commit()



        return jsonify({

            "reply":reply,

            "chat_id":chat_id

        })



    except Exception as e:


        traceback.print_exc()


        return jsonify({

            "reply":"Something went wrong"

        })








# =========================
# SIDEBAR HISTORY
# =========================

@app.route("/history")
@login_required
def history():

    chats = ChatSession.query.filter_by(

        user_id=current_user.id

    ).order_by(

        ChatSession.created_at.desc()

    ).all()



    return jsonify([


        {

            "id":chat.id,

            "title":chat.title

        }


        for chat in chats

    ])








# =========================
# OPEN CHAT
# =========================

@app.route("/load_chat/<int:chat_id>")
@login_required
def load_chat(chat_id):


    messages = ChatMessage.query.filter_by(

        session_id=chat_id

    ).order_by(

        ChatMessage.timestamp

    ).all()



    return jsonify([


        {

            "role":msg.role,

            "message":msg.message

        }


        for msg in messages

    ])








# =========================
# DELETE CHAT
# =========================

@app.route("/delete_chat/<int:chat_id>", methods=["DELETE"])
@login_required
def delete_chat(chat_id):


    ChatMessage.query.filter_by(

        session_id=chat_id

    ).delete()



    chat = ChatSession.query.filter_by(

        id=chat_id,

        user_id=current_user.id

    ).first()



    if chat:

        db.session.delete(chat)

        db.session.commit()



    return jsonify({

        "message":"Deleted"

    })








if __name__=="__main__":

    app.run(debug=True)