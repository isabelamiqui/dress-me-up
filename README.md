# capstone-capstone-project-group-6

# Use pip install flask flask_sqlalchemy first
# Use python app.py to run app

# Running the Tests 
We use **pytest** for automated testing. The tests use a temporary in-memory database, so they never change the real `wardrobe.db`.

1. Install the required libraries (only needed once):

```
pip install flask flask-sqlalchemy pytest
```

2. From the project folder, run:

```
python -m pytest
```
### What the tests check

* The home page loads successfully.
* The About page loads and shows "About Dress Me Up".
* When the closet is empty, the home page shows the message "Your closet is waiting"
* A clothing item without a photo is not saved, and the page keeps working.
* A clothing item with a photo is saved to the database.


