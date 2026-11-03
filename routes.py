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