# Dress Me Up 👗

**An AI stylist for the clothes you already own.**

Most people have a closet full of clothes and still feel like they have nothing to wear. Dress Me Up keeps your wardrobe in one place and uses AI to suggest outfits from what you already have, so you don't need to buy something new.

Built by a team of three as our Senior Capstone Project at the University of West Florida (Fall 2026).

📺 **[Watch the demo (Isabela's portfolio)](https://claude.ai/artifact/JmiJCrdJ9yUQtXjXsq1BKP)** · [User documentation video](https://youtu.be/HdBQLAUwN5I) · [Technical documentation video](https://youtu.be/BjcnIjoSNg0)

---

## How it works

1. **Upload** a photo of a piece of clothing and tag its type, color, pattern, formality and season.
2. **Browse** your closet by category, or drag pieces into the **Outfit Builder** to make a look yourself.
3. **Ask the AI Stylist** where you're going. It suggests an outfit using only the clothes in your closet.
4. **Confirm and save.** The AI never saves anything on its own: it asks first, and only saves the outfit after you say yes.

## Features

- 👚 **Digital closet** with photo uploads and categories
- 🧩 **Drag-and-drop Outfit Builder**
- ✨ **AI Stylist chat** powered by the Google Gemini API
- ✅ **Human-in-the-loop confirmation** before the AI saves an outfit
- 🧺 **Laundry basket** to hide pieces that are being washed from the closet and the AI Stylist
- 🔐 **User accounts** with secure password hashing and password-strength rules
- 🧪 **Automated tests** with pytest

## Built with

| Area | Tools |
| --- | --- |
| Backend | Python, Flask, Flask-Login, SQLAlchemy |
| Database and storage | Supabase (PostgreSQL + image storage) |
| AI | Google Gemini API |
| Testing | pytest |
| Deployment | Render |
| Collaboration | Git, GitHub, GitHub Projects |

## Team

| Name | Role |
| --- | --- |
| **Isabela Miqui** | Testing Lead → Security Lead. Built the AI Stylist chat with Gemini, the save-with-confirmation step, user login and accounts, password-strength rules, and the test setup. |
| **Sophia** | Team Lead. Security, and the clothing categorization feature. |
| **Cameron Schuster** | DevOps Lead. Database migration to Supabase, deployment on Render, and the laundry basket feature. |

Course: CIS 4592 Senior Capstone Project, University of West Florida. Instructor: Dr. E.L. Fridge.

---

## Running it locally

### 1. Install the required libraries (only needed once)

```
pip install -r requirements.txt
```

### 2. Set up your environment

Copy the `.env.example` file to a new file called `.env` and fill in your own values:

- Your **Supabase** project URL and key. In Supabase, also create a storage bucket called `clothing-images`.
- Your **Gemini API key** (you can get a free one from Google AI Studio).
- A random **SECRET_KEY** for Flask.

> ⚠️ Never commit your `.env` file. It holds your private keys.

### 3. Start the app

```
python app.py
```

Then open http://127.0.0.1:5000 in your browser. Press `CTRL + C` in the terminal to stop the app.

## Password requirements

To create an account, passwords must:

- Be at least 8 characters long
- Include at least one uppercase letter
- Include at least one number
- Include at least one special character (for example: ! @ # $)

If a password is missing one of these, the app explains what is missing and does not create the account.

## Running the tests

The tests use a temporary in-memory database, so they never change your real data. From the project folder, run:

```
python -m pytest
```

If you get an error about `hashlib` and `scrypt`, your computer is using an older version of Python. Run `python3 -m pytest` instead.

All tests are documented in [`docs/tests.md`](docs/tests.md).

## Project videos

- [Development Checkpoint 1](https://youtu.be/nW2ewNMkM2I)
- [Development Checkpoint 2](https://youtu.be/kdhmdWwFE00)
- [User documentation](https://youtu.be/HdBQLAUwN5I)
- [Technical documentation](https://youtu.be/BjcnIjoSNg0)

Timestamps are in each video's description.

## AI disclosure

Claude and GitHub Copilot were used to help style the application and to help plan how tests would apply to our project.
