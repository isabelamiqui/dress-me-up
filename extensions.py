from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Used to initialize the database connection. 
db = SQLAlchemy()

# Used to manage user login sessions.
login_manager = LoginManager()
login_manager.login_view = "login"