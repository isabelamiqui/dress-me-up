# Capstone Project Team 2

1. Install the required libraries (only needed once):

```
pip install flask flask-sqlalchemy psycopg2-binary python-dotenv pytest supabase
```

2. Make sure to follow the .env.example file in order to set up Supabase database, a storage bucket called "clothing-images" should
be created on Supabase as well.

# Running the Application
3. In order to run the application, use:
```
python app.py
```

4. Hold ctrl on Windows or command on Mac and click http://127.0.0.1:5000

# Exiting the Application
5. Hold CTRL + C to exit the application

# Running the Tests 
We use **pytest** for automated testing. The tests use a temporary in-memory database, so they never change the real `wardrobe.db`.



From the project folder, run:

```
python -m pytest
```
### What the tests check

* The home page loads successfully.
* The About page loads and shows "About Dress Me Up".
* When the closet is empty, the home page shows the message "Your closet is waiting"
* A clothing item without a photo is not saved, and the page keeps working.
* A clothing item with a photo is saved to the database.

## Demonstration Videos
Development Checkpoint 1 Video Link: https://youtu.be/nW2ewNMkM2I

Note: Timestamps are found in the youtube video description.

## Disclaimer
Claude was used to help stylize the application and help figure out how tests would apply to our project