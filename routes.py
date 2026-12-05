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
            if not re.search(r"[A-Z]", password):
                raise ValueError("Password must include at least one uppercase letter")
            if not re.search(r"[0-9]", password):
                raise ValueError("Password must include at least one number")
            if not re.search(r"[^A-Za-z0-9]", password):
                raise ValueError("Password must include at least one special character (like ! @ # $)")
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
        suggested_items = []

        if request.method == "POST":
            user_message = request.form.get("message", "").strip()

            if user_message:
                try:
                    ai_reply, item_ids = services.ask_stylist(current_user.id, user_message)
                    suggested_items = [item for item in services.get_all_items(current_user.id) if item.id in item_ids]
                except Exception as e:
                    print(f"AI stylist error: {e}", flush=True)
                    ai_reply = "Sorry, the AI stylist is not available right now. Please try again."

        return render_template("stylist.html", user_message=user_message, ai_reply=ai_reply, suggested_items=suggested_items)

    # Saves the outfit suggested by the AI stylist, only after the user confirms it.
    @app.route("/stylist/save-outfit", methods=["POST"])
    @login_required
    def save_ai_outfit():
        outfit_name = request.form.get("outfit_name", "").strip()
        item_ids = request.form.getlist("item_ids")

        if not outfit_name or not item_ids:
            flash("Outfit name and items are required.", "error")
            return redirect(url_for("stylist"))

        try:
            # Places the items side by side so the outfit shows up nicely on the Outfits page.
            outfit_items = []
            for index, item_id in enumerate(item_ids):
                outfit_items.append({
                    "item_id": int(item_id),
                    "position_x": 20 + index * 170,
                    "position_y": 20
                })

            services.save_outfit(outfit_name, outfit_items, current_user.id)

        except ValueError as e:
            from extensions import db
            db.session.rollback()
            flash(str(e), "error")
            return redirect(url_for("stylist"))

        return redirect(url_for("saved_outfits"))

    # Laundry basket page
    @app.route("/laundry")
    @login_required
    def laundry():
        items = services.get_laundry_items(current_user.id)
        return render_template("laundry.html", items=items)

    # Moves an item from the closet to the laundry basket
    @app.route("/laundry/add/<int:item_id>", methods=["POST"])
    @login_required
    def add_to_laundry(item_id):
        try:
            services.set_laundry(item_id, current_user.id, True)
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("home"))

    # Moves an item from the laundry basket back to the closet
    @app.route("/laundry/remove/<int:item_id>", methods=["POST"])
    @login_required
    def remove_from_laundry(item_id):
        try:
            services.set_laundry(item_id, current_user.id, False)
        except ValueError as e:
            flash(str(e), "error")
        return redirect(url_for("laundry"))

        # Permanently deletes a clothing item from the closet or laundry basket.
    @app.route("/item/delete/<int:item_id>", methods=["POST"])
    @login_required
    def delete_clothing_item(item_id):
        return_to = request.form.get("return_to", "home")

        try:
            services.delete_item(item_id, current_user.id)
            flash("Clothing item deleted successfully.", "success")

        except ValueError as e:
            flash(str(e), "error")

        except Exception as e:
            from extensions import db
            db.session.rollback()
            print(f"Item deletion error: {e}", flush=True)
            flash("Something went wrong while deleting the clothing item.", "error")

        # Only allow redirects to these two known pages.
        if return_to == "laundry":
            return redirect(url_for("laundry"))

        return redirect(url_for("home"))

    # Permanently deletes a saved outfit.
    @app.route("/outfit/delete/<int:outfit_id>", methods=["POST"])
    @login_required
    def delete_saved_outfit(outfit_id):
        try:
            services.delete_outfit(outfit_id, current_user.id)
            flash("Saved outfit deleted successfully.", "success")

        except ValueError as e:
            flash(str(e), "error")

        except Exception as e:
            from extensions import db
            db.session.rollback()
            print(f"Outfit deletion error: {e}", flush=True)
            flash("Something went wrong while deleting the outfit.", "error")

        return redirect(url_for("saved_outfits"))
     