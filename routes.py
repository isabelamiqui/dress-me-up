import re

from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

import ai_service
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
                categories = {
                    "clothing_type": clothing_type,
                    "color": color,
                    "pattern": pattern,
                    "formality": formality,
                    "season": season,
                }
                if any(not value for value in categories.values()):
                    try:
                        suggestions = ai_service.categorize_clothing(
                            uploaded_file.read(ai_service.MAX_IMAGE_SIZE + 1),
                            uploaded_file.mimetype or "",
                        )
                        uploaded_file.seek(0)
                        categories = {
                            field: categories[field] or suggestions[field]
                            for field in categories
                        }
                    except (ValueError, ai_service.GeminiError) as error:
                        uploaded_file.seek(0)
                        flash(
                            f"Item added, but Gemini could not fill in missing details: {error}",
                            "error",
                        )

                services.add_item(
                    item_name,
                    uploaded_file,
                    current_user.id,
                    categories["clothing_type"] or clothing_type,
                    categories["color"] or color,
                    categories["pattern"] or pattern,
                    categories["formality"] or formality,
                    categories["season"] or season
                )

            return redirect(url_for("home"))

        clothes = services.get_all_items(current_user.id)
        return render_template("home.html", clothes=clothes)

    # About page
    @app.route("/about")
    def about():
        return render_template("about.html")

    # A route used for the AI stylist page.
    @app.route("/stylist")
    @login_required
    def stylist():
        return render_template("stylist.html")

    # An API endpoint which is used to communicate with the Gemini API for outfit suggestions.
    @app.route("/api/stylist", methods=["POST"])
    @login_required
    def stylist_chat():
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return {"error": "A message is required."}, 400
        message = data.get("message")
        if not isinstance(message, str) or not message.strip() or len(message) > 1000:
            return {"error": "Enter a message of up to 1,000 characters."}, 400

        raw_history = data.get("history", [])
        if not isinstance(raw_history, list):
            return {"error": "Conversation history must be a list."}, 400
        history = [
            {"role": entry["role"], "content": entry["content"][:1000]}
            for entry in raw_history[-8:]
            if isinstance(entry, dict)
            and entry.get("role") in ("user", "model")
            and isinstance(entry.get("content"), str)
        ]

        clothes = services.get_all_items(current_user.id)
        wardrobe = [
            {
                "id": item.id,
                "name": item.item_name,
                "type": item.clothing_type or "",
                "color": item.color or "",
                "pattern": item.pattern or "",
                "formality": item.formality or "",
                "season": item.season or "",
            }
            for item in clothes
        ]

        try:
            recommendation = ai_service.suggest_outfit(
                message.strip(),
                wardrobe,
                history,
            )
        except ai_service.GeminiConfigurationError as error:
            return {"error": str(error)}, 503
        except ai_service.GeminiError as error:
            return {"error": str(error)}, 502

        closet_by_id = {item.id: item for item in clothes}
        suggested_items = []
        seen_ids = set()
        for item_id in recommendation["item_ids"]:
            if item_id in closet_by_id and item_id not in seen_ids:
                item = closet_by_id[item_id]
                suggested_items.append(
                    {
                        "id": item.id,
                        "name": item.item_name,
                        "image": item.image_name,
                        "type": item.clothing_type or "",
                    }
                )
                seen_ids.add(item_id)

        return {
            "reply": recommendation["reply"],
            "items": suggested_items,
        }

    # An API endpoint used for categorizing clothing items using the Gemini API.
    @app.route("/api/categorize-item", methods=["POST"])
    @login_required
    def categorize_item():
        uploaded_file = request.files.get("imageFile")
        if not uploaded_file or not uploaded_file.filename:
            return {"error": "Choose a clothing photo first."}, 400

        try:
            categories = ai_service.categorize_clothing(
                uploaded_file.read(ai_service.MAX_IMAGE_SIZE + 1),
                uploaded_file.mimetype or "",
            )
        except ValueError as error:
            return {"error": str(error)}, 400
        except ai_service.GeminiConfigurationError as error:
            return {"error": str(error)}, 503
        except ai_service.GeminiError as error:
            return {"error": str(error)}, 502

        return categories
    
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