from flask import Flask

# Used to initialize the Flask application
app = Flask(__name__)

# Helps define the route for the homepage
@app.route("/")
def hello_world():
    return "<h1>Hello, World!</h1><p>Welcome to your simple Flask app.</p>"

# Runs the app if executed
if __name__ == "__main__":
    app.run(debug=True)