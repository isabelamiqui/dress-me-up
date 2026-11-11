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
### What the tests check

**Closet (`test_app.py`)**
* User is registered to the application correctly.
* User cannot be registered if invalid information is entered.
* User can login with the correct information.
* User cannot login with the incorrect information.
* User cannot access home page unless they are logged in.
* Logout should return user to login page.
* User cannot access another user's clothing.
* The home page loads successfully.
* The About page loads and shows "About Dress Me Up".
* When the closet is empty, the home page shows the message "Your closet is waiting"
* A clothing item without a photo is not saved, and the page keeps working.
* A clothing item with a photo is saved to the database.

**Outfit builder (`test_outfits.py`)**
* Saving an outfit stores it's name and position.
* All clothing pieces associated with an outfits is within the outfit.
* Saved outfits are listed newest first, but the list should be empty if nothing is saved.
* Clothing should stay in the closet even if the outfit was deleted.
* Outfits should only be saved if there is a name or clothing items.
* If saving fails part-way through, then the outfit shouldn't be saved to the database.
* All closet items should be on the home page as draggable cards.
* Saved outfits and it's associated clothing items should show up in the "Saved Outfits" page.

**Integration Test**
1. The closet should show that there is draggable items
2. An outfit should then be saved
3. The outfit should appear on the saved outfits page
4. Outfit clothing item positions are correctly stored.

## Demonstration Videos
Development Checkpoint 1 Video Link: https://youtu.be/nW2ewNMkM2I

Development Checkpoint 2 Video Link: https://youtu.be/kdhmdWwFE00

Note: Timestamps are found in the youtube videos description.

## Disclaimer
Claude was used to help stylize the application and help figure out how tests would apply to our project.