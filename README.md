# Capstone Project Team 2

# Accessing Web App
**Live app:** https://capstone-capstone-project-group-6.onrender.com

The app is hosted on Render and is open to anyone with the link. No login or installation is needed. Open it in any web browser.
**Note:** Since the application runs on the free tier, it might take about 15 minutes to start up due to inactivity. It will load eventually if stuck at first.

# For running locally
1. Install the required libraries (only needed once):

```
pip install -r requirements.txt
```

2. Make sure to follow the .env.example file in order to set up Supabase database, a storage bucket called "clothing-images" should
be created on Supabase as well.

In your environment file, the `GEMINI_API_KEY` section is used to enable use for the AI Stylist for the application. The AI stylist will use clothing items from your closet in order to figure out outfit suggestions.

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
### IMPORTANT: All tests are documented in docs/tests.md

## Demonstration Videos
Development Checkpoint 1 Video Link: https://youtu.be/nW2ewNMkM2I

Development Checkpoint 2 Video Link: https://youtu.be/kdhmdWwFE00

Note: Timestamps are found in the youtube videos description.

## Disclaimer
Claude was used to help stylize the application and help figure out how tests would apply to our project. Github Copilot was used in order to help set up Gemini with the project.