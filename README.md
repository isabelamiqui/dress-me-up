# Capstone Project Team 2

# Accessing Web App
**Live app:** https://capstone-capstone-project-group-6.onrender.com

The app is hosted on Render and is open to anyone with the link. No installation is needed. Open it in any web browser and create an account to start using it.
**Note:** Since the application runs on the free tier, it might take about 15 minutes to start up due to inactivity. It will load eventually if stuck at first.

# Password Requirements
To create an account, passwords must:
- Be at least 8 characters long
- Include at least one uppercase letter
- Include at least one number
- Include at least one special character (for example: ! @ # $)

If a password does not meet one of these rules, the app shows a message explaining what is missing and the account is not created.

# For running locally
1. Install the required libraries (only needed once):

```
pip install -r requirements.txt
```

2. Make sure to follow the .env.example file in order to set up Supabase database, a storage bucket called "clothing-images" should
be created on Supabase as well.

# Running the Application
3. In order to run the application locally, use:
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
**Note:** If you get an error about `hashlib` and `scrypt`, your computer is using an older version of Python. Run the tests with `python3 -m pytest` instead.

### IMPORTANT: All tests are documented in docs/tests.md

## Demonstration Videos
Development Checkpoint 1 Video Link: https://youtu.be/nW2ewNMkM2I

Development Checkpoint 2 Video Link: https://youtu.be/kdhmdWwFE00

User Documentation Video Link: https://youtu.be/HdBQLAUwN5I

Technical Documentation Video Link: https://youtu.be/BjcnIjoSNg0

Note: Timestamps are found in the youtube videos description.

## Disclaimer
Claude and Copilot were used to help stylize the application and help figure out how tests would apply to our project.