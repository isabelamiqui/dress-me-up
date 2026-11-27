import re

from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

import services

def register_routes(app):

    # Home Page
    @app.route("/", methods=["GET", "POST"])
    @login_required
    def home():
        if request.method == "POST":
            item_name = request.form.get("itemName")
            uploaded_file = request.files.get("imageFile")
            clothing_type = request.form.get("clothingType")
            color = request.form.get("color")
            pattern = request.form.get("pattern")
            formality = request.form.get("formality")
            season = request.form.get("season")


            if item_name and uploaded_file and uploaded_file.filename != "":
                services.add_item(
                    item_name,
                    uploaded_file,
                    current_user.id,
                    clothing_type,
                    color,
                    pattern,
                    formality,
                    season
                )

            return redirect(url_for("home"))

        clothes = services.get_all_items(current_user.id)
        return render_template("home.html", clothes=clothes)

    # About page
    @app.route("/about")
    def about():
        return render_template("about.html")
    
    # Saved Outfits page
    @app.route("/saved-outfits")
    @login_required
    def saved_outfits():
        outfits = services.get_all_outfits(current_user.id)

        return render_template(
            "saved-outfits.html",
            outfits=outfits
        )
    
     # Save an outfit
    @app.route("/save-outfit", methods=["POST"])
    @login_required
    def save_outfit():
        data = request.get_json()

        outfit_name = data.get("name")
        outfit_items = data.get("items")

        if not outfit_name or not outfit_items:
            return {"error": "Outfit name and items are required."}, 400

        try:
            outfit = services.save_outfit(outfit_name, outfit_items, current_user.id)

            return {
                "message": "Outfit saved successfully!",
                "outfit_id": outfit.id
            }, 201

        except ValueError as e:
            from extensions import db
            db.session.rollback()
            return {"error": str(e)}, 400

        except Exception as e:
            from extensions import db
            db.session.rollback()
            return {"error": str(e)}, 500

    # Registration page
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "GET":
            return render_template("register.html")

        email = request.form.get("email", "").strip().lower()
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        try:
            if not email or not name or not password:
                raise ValueError("All fields are required")
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
                raise ValueError("Please enter a valid email")
            if len(password) < 8:
                raise ValueError("Password must be at least 8 characters")
            if password != confirm_password:
                raise ValueError("Passwords do not match")

            services.register_user(email, name, password)
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))

        except ValueError as e: 
            flash(str(e), "error")
            return render_template("register.html", email=email, name=name)

    # Login page
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html")

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        try:
            user = services.authenticate_user(email, password)
            login_user(user)
            return redirect(url_for("home"))

        except ValueError as e:
            flash(str(e), "error")
            return render_template("login.html", email=email)

    # Logout route
    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    # AI Stylist chat page
    @app.route("/stylist", methods=["GET", "POST"])
    @login_required
    def stylist():
        user_message = None
        ai_reply = None

        if request.method == "POST":
            user_message = request.form.get("message", "").strip()

            if user_message:
                try:
                    ai_reply = services.ask_stylist(current_user.id, user_message)
                except Exception:
                    ai_reply = "Sorry, the AI stylist is not available right now. Please try again."

        return render_template("stylist.html", user_message=user_message, ai_reply=ai_reply)

