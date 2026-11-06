from flask import render_template, request, redirect, url_for

import services

def register_routes(app):

    # Home Page
    @app.route("/", methods=["GET", "POST"])
    def home():
        if request.method == "POST":
            item_name = request.form.get("itemName")
            uploaded_file = request.files.get("imageFile")

            if item_name and uploaded_file and uploaded_file.filename != "":
                services.add_item(item_name, uploaded_file)

            return redirect(url_for("home"))

        clothes = services.get_all_items()
        return render_template("home.html", clothes=clothes)

    # About page
    @app.route("/about")
    def about():
        return render_template("about.html")
    
    # Saved Outfits page
    @app.route("/saved-outfits")
    def saved_outfits():
        outfits = services.get_all_outfits()

        return render_template(
            "saved-outfits.html",
            outfits=outfits
        )
    
     # Save an outfit
    @app.route("/save-outfit", methods=["POST"])
    def save_outfit():
        data = request.get_json()

        outfit_name = data.get("name")
        outfit_items = data.get("items")

        if not outfit_name or not outfit_items:
            return {"error": "Outfit name and items are required."}, 400

        try:
            outfit = services.save_outfit(outfit_name, outfit_items)

            return {
                "message": "Outfit saved successfully!",
                "outfit_id": outfit.id
            }, 201

        except Exception as e:
            from extensions import db
            db.session.rollback()
            return {"error": str(e)}, 500