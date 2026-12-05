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

**Laundry ('test_app.py)**
* Laundry page lists only items in the laundry basket.
* Laundry page only lists clothing items assigned to a user.
* The laundry page cannot accept a clothing item from another user.
* A user's clothing item can be moved into laundry and back to the closet.
* A user cannot move another user's items into or out of laundry.
* User cannot access the laundry page unless they are logged in.

**AI Stylist (`test_app.py`)**
* Test for making sure navigation links work.
* Test to make sure that the describe closet function returns a message if the closet is empty.
* Test which is used to make sure the describe closet function returns a description that includes all item categories.
* A test which is used to make sure that the describe closet function only includes items from the requested user and not nonrelated users.
* A test which is used to make sure that the ask stylist function includes the user's message and closet description within the prompt sent to Gemini.
* A test which is used to make sure that the ask stylist function uses the Gemini API key configured within the environment variables.
* A test which is used to make sure that the ask stylist function uses the correct Gemini model when generating content.

**Item Categorization (`test_app.py`)**
* Check that a categorized item is saved to the database.
* Check that each category is saved correctly when adding a categorized item.
* Check that colors are saved correctly when adding a categorized item.
* Check that colors are saved correctly when adding a categorized item.
* Check that patterns are saved correctly when adding a categorized item.
* Check that formality is saved correctly when adding a categorized item.
* Check that seasons are saved correctly when adding a categorized item.

**Registration and Login (`test_app.py`)**
* Check that a valid email format is accepted during registration.
* Check that an email gets rejected if it doesn't have a domain suffix.
* Check that a password has exactly eight characters to meet the minimum length requirement.
* Check that a password below the minimum length is rejected during registration.
* Check that mismatched passwords are rejected during registration.
* Check that duplicate emails are rejected during registration.
* Check that a password without an uppercase letter is rejected during registration.
* Check that a password without a number is rejected during registration.
* Check that a password without a special character is rejected during registration.

**Outfit builder (`test_outfits.py`)**
* Saving an outfit stores it's name and position.
* All clothing pieces associated with an outfits is within the outfit.
* Saved outfits are listed newest first, but the list should be empty if nothing is saved.
* Clothing should stay in the closet even if the outfit was deleted.
* Outfits should only be saved if there is a name or clothing items.
* If saving fails part-way through, then the outfit shouldn't be saved to the database.
* All closet items should be on the home page as draggable cards.
* Saved outfits and it's associated clothing items should show up in the "Saved Outfits" page.
* Test for making sure that the saved outfits page displays multiple outfits alongside their clothing items correctly.
* A test which is used to make sure that the resized dimension of an outfit item is saved in the database.

**Delete functionality (`test_deletion.py`)**
* Deleting a clothing item removes the item without deleting an outfit.
* Deleting a clothing item removes its image from Supabase.
* A Supabase failure does not undo the clothing item database deletion.
* A user cannot delete another user's clothing item.
* Deleting an outfit does not delete items alongside it.
* A user cannot delete another user's saved outfit.

## Integration Tests

**Test for checking that clothing items are correctly stored**
1. The closet should show that there is draggable items.
2. An outfit should then be saved.
3. The outfit should appear on the saved outfits page.
4. Outfit clothing item positions are correctly stored.

**Test for checking that all category values are saved together when adding a categorized item.**
1. Clothing item is created for logged-in user.
2. The item is assigned a type, color, pattern, formality, and season.
3. The clothing item is found within the database using it's ID.
4. The saved category values are compared the the values provided.
5. Test passes with matching values.

**Test for checking that the stylist page submits a message and displays the reply.**
1. A logged-in user submits a message on the stylist page.
2. The message is trimmed and sent to the stylist service with the user’s ID.
3. The stylist AI returns a reply.
4. The page displays the submitted message and reply.
5. The test passes when the response is successful and the expected message and reply are displayed.

**Test for checking that clothing items do move between the closet and laundry basket**

1. An authenticated user's clothing item is created and appears in the closet.
2. The clothing item is moved to the laundry basket.
3. The clothing item does not show up in the closet and appears on the laundry page.
4. The clothing item is moved back into the closet.
5. The clothing item appears in the closet and no longer shows up in the laundry page.

**Test for checking that clothing items and saved outfits can be deleted**

1. A logged-in user creates a clothing item and saves an outfit which contains it.
2. The item is deleted and the user is redirected to the home page.
3. The item and its outfit reference no longer exist in the database.
4. The saved outfit is deleted and the user is redirected to the saved outfits page.
5. The outfit and its references no longer exist in the database.