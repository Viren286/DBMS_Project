# HUSN (Help Yourself Now)

A fitness and health tracking app built for our DBMS course: a MySQL database with triggers, plus a Streamlit front end for login and registration.

By Yatharth Bansal, Viren Poswal and Shivam Harit (IIIT Delhi). The full project proposal is in [DBMS_PROJECT.md](DBMS_PROJECT.md).

## What's in the repo

| File | What it is |
| :--- | :--- |
| `HUSN.sql` | Creates the `HUSN` database (users, workout routines, sessions, exercises, sets, health metrics, goals, leaderboard) and loads sample data |
| `triggers.sql` | Triggers: log a health-metric row when a user's weight changes, and calculate BMI automatically on insert |
| `app.py` | Streamlit login and registration page |
| `utils.py` | Database connection, password hashing and validation |
| `2026-04-17 23-20-22.mkv` | Demo recording |

## Setup

1. Install MySQL 8 and Python 3.10+.
2. Create the database and triggers:
   ```bash
   mysql -u <user> -p < HUSN.sql
   mysql -u <user> -p < triggers.sql
   ```
3. Install the Python packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Give the app your database login through environment variables (nothing is hard-coded):
   ```bash
   # macOS / Linux
   export HUSN_DB_USER=<user>
   export HUSN_DB_PASSWORD=<password>
   # Windows PowerShell
   $env:HUSN_DB_USER="<user>"; $env:HUSN_DB_PASSWORD="<password>"
   ```
   Optional: `HUSN_DB_HOST` (default `localhost`) and `HUSN_DB_NAME` (default `HUSN`).
5. Run it:
   ```bash
   streamlit run app.py
   ```

The sample users in `HUSN.sql` share the demo password `Pass123@`, for example `viren@gmail.com` or the admin account `admin@husn.com`.

## Passwords

New passwords are stored as salted PBKDF2-SHA256 hashes. The sample users are created with MySQL's unsalted `SHA2(...)`. Those still work, and each one is upgraded to a salted hash the first time that user logs in.
