# Setup Guide: from an empty computer to a working project

Follow this in order. It takes about 60 to 90 minutes the first time. Every step says **why**, **what to do**, and **how to know it worked**. Windows is explained in full (most students use it); macOS/Linux differences are in Part 8. If you cannot install software on your computer, use the cloud path in Part 9.

> **Honest note.** The steps follow the usual installer screens of each tool. Screens change a little between versions, so follow the *idea* of each step. If a screen differs, the troubleshooting table in Part 11 and the exact error text will point you to the fix.

## Part 0: What you are installing, and why

| Tool | What it is | Why you need it |
|---|---|---|
| Python 3.11 or 3.12 | The programming language | Runs the pipeline (`src/`). |
| pip | Python's package installer (comes with Python) | Installs pandas, SQLAlchemy, dbt and the others. |
| PostgreSQL | The database server | Your **warehouse**: where staging and the star schema live. |
| pgAdmin 4 | A window for PostgreSQL (comes with it) | Run SQL, look at tables, take screenshots. |
| Git | Version control | Makes the commits your project needs. |
| GitHub account | Online home for your repo | The submission contains your repo link. |
| VS Code | A code editor | Edit files and run the terminal in one place. |

Why 3.11 or 3.12? dbt and the database driver support these well. The very newest Python release can lag behind, so avoid it for this project.

## Part 1: A folder and a terminal

1. Create a folder for your work, for example `C:\Users\<you>\projects`.
2. A **terminal** is a text window where you type commands. On Windows use **PowerShell**: press the Windows key, type `PowerShell`, press Enter. Commands in this guide are typed there and followed by Enter.
3. Useful first commands:
```
pwd            # shows which folder you are in
dir            # lists files (macOS/Linux: ls)
cd projects    # moves into a folder
```

## Part 2: Install Python

1. Go to **python.org**, open Downloads, choose Python **3.12** (or 3.11) for Windows, and run the installer.
2. **On the first screen, tick "Add python.exe to PATH"** before clicking Install. (PATH is the list of places Windows looks for programs. If you forget, `python` will not be recognised.)
3. Close PowerShell and open a new one. Check:
```
python --version
pip --version
```
**You should see:** `Python 3.12.x` and a pip version. If `python` is not recognised, see Part 11.

## Part 3: Install PostgreSQL and pgAdmin (your warehouse)

1. Go to **postgresql.org**, Download, Windows, and use the installer from EDB. Choose a current stable version (16 or newer is fine).
2. In the installer:
   - Components: keep **PostgreSQL Server**, **pgAdmin 4** and **Command Line Tools**. You can untick Stack Builder.
   - Data directory: keep the default.
   - **Password for the superuser `postgres`:** choose one and **write it down**. You cannot recover it easily.
   - Port: keep **5432**. Locale: default.
3. Finish the installer. PostgreSQL now runs in the background as a service.
4. Open **pgAdmin 4** from the Start menu. Set a master password if asked (this protects pgAdmin only). In the left tree open Servers, then PostgreSQL; enter the `postgres` password.
5. **Create the warehouse database:** right-click Databases, Create, Database, name it `retail_dw`, Save.

**You should see:** `retail_dw` under Databases.

**Optional: `psql` in PowerShell.** `psql` is PostgreSQL's command-line client. Add `C:\Program Files\PostgreSQL\<version>\bin` to PATH (Start, "Edit the system environment variables", Environment Variables, Path, Edit, New, paste the folder, OK). Then in a new PowerShell:
```
psql -U postgres -h localhost -d retail_dw -c "select version();"
```
Enter your password. A version line means it works. You can skip this; pgAdmin is enough.

## Part 4: Install Git and VS Code, and set your identity

1. **Git:** download from **git-scm.com** and accept the default options. Check in a new PowerShell: `git --version`.
2. **VS Code:** download from **code.visualstudio.com**. Open it, press Ctrl+Shift+X, search "Python", install the Microsoft Python extension.
3. Tell Git who you are (appears on commits). Use your real name and the email you will use on GitHub:
```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

## Part 5: GitHub account and an empty repository

1. Create a free account at **github.com** (verify your email).
2. Click New repository. Name it `retail-data-platform`, choose **Private** or Public as your instructor requires, **do not** add a README or .gitignore (the project already has them), then Create.
3. Copy the repository address that GitHub shows, like `https://github.com/<you>/retail-data-platform.git`.

## Part 6: Get the project onto your computer

1. Copy `retail-data-platform-rebuild.zip` to your projects folder. Right-click, **Extract All**. You get a folder `retail-data-platform` containing `README.md`, `src`, `sql`, `dbt_project`, `docs` and more.
2. Open it in VS Code: File, Open Folder, choose `retail-data-platform`. Open the terminal inside VS Code: Terminal, New Terminal (it opens in the right folder).
3. Check you are in the right place:
```
dir
```
You should see `src`, `sql`, `requirements.txt` and the other items.

### 6.1 Create a virtual environment and install packages
A **virtual environment** is a private box of Python packages for this one project, so projects never clash.
```
python -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell says "running scripts is disabled", run this once, then repeat the activate command:
```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
When it works, `(.venv)` appears at the start of your prompt. **Always activate it in each new terminal.** Then:
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```
This downloads pandas, SQLAlchemy, psycopg2-binary, python-dotenv and dbt-postgres. It takes a few minutes. Check:
```
pip list
dbt --version
```
**You should see:** the packages listed and a dbt version with the `postgres` plugin.

### 6.2 Run the offline unit tests (needs no database)
```
python -m unittest discover -s tests -v
```
**You should see:** `Ran 13 tests` and `OK`. If this passes, Python and the packages are installed correctly.

### 6.3 Make your first Git commit and push
```
git init
git add .
git status
```
Read the `git status` list. **`.env` must not appear** (it does not exist yet, and it is in `.gitignore`). Then:
```
git commit -m "Initial project structure"
git branch -M main
git remote add origin https://github.com/<you>/retail-data-platform.git
git push -u origin main
```
A browser window may ask you to sign in to GitHub; do so. Refresh the GitHub page: your files appear. Making small commits like this as you progress (at least 15 in total) is a project requirement; the commit plan is in the Learning Guide, Part 9.

## Part 7: Fill in your settings

1. Copy the template to a real settings file:
```
copy .env.example .env
```
2. Open `.env` in VS Code and fill it in. The **source** values come from the course portal (host, database, username, password). The **warehouse** values are for the PostgreSQL you just installed:

| Setting | Value |
|---|---|
| `SOURCE_DB_HOST` | host shown in the portal |
| `SOURCE_DB_PORT` | 5432 (or what the portal shows) |
| `SOURCE_DB_NAME` | `postgres` (as shown in the portal) |
| `SOURCE_DB_USER` | the read-only username from the portal |
| `SOURCE_DB_PASSWORD` | the password from the portal |
| `SOURCE_DB_SSLMODE` | `require` |
| `WAREHOUSE_DB_HOST` | `localhost` |
| `WAREHOUSE_DB_PORT` | `5432` |
| `WAREHOUSE_DB_NAME` | `retail_dw` |
| `WAREHOUSE_DB_USER` | `postgres` |
| `WAREHOUSE_DB_PASSWORD` | the password you chose in Part 3 |

3. **Never** commit `.env` and never paste passwords into README, code or chat.
4. Test the connections:
```
python scripts/check_connection.py
```
**You should see two lines:** `SOURCE ok. shop.customers rows: <number>` and `WAREHOUSE ok. Server version: <version>`. This is the first milestone in the capstone guide.

## Part 8: dbt setup

dbt needs its own connection file called `profiles.yml`. It does **not** read your `.env`.

1. Create dbt's folder and copy the simple profile there:
```
mkdir $env:USERPROFILE\.dbt
copy dbt_project\profiles.yml.simple $env:USERPROFILE\.dbt\profiles.yml
```
2. Open `C:\Users\<you>\.dbt\profiles.yml` and replace `YOUR_WAREHOUSE_PASSWORD` with your warehouse password. This file lives outside your project, so Git never sees it.
3. Test it:
```
cd dbt_project
dbt debug
```
**You should see:** `All checks passed!` at the end. (It needs your warehouse to exist; the schemas appear after you run the pipeline once.)
4. Download the dbt package: `dbt deps`.

**macOS/Linux differences:** use `source .venv/bin/activate` to activate; `cp` instead of `copy`; the dbt folder is `~/.dbt/`; `mkdir -p ~/.dbt && cp dbt_project/profiles.yml.simple ~/.dbt/profiles.yml`. Install Postgres with the installer from postgresql.org or Homebrew (`brew install postgresql`), Python from python.org or your package manager.

## Part 9: No admin rights, or cannot install? Use the cloud

- **GitHub Codespaces** (free allowance for students): on your repo page choose Code, Codespaces, Create. You get VS Code in the browser with Python and a terminal. Run `pip install -r requirements.txt` there.
- **Warehouse without installing PostgreSQL:** create a free project at **supabase.com** (separate from the course's source database) and use its connection details as the `WAREHOUSE_DB_*` values. Use `WAREHOUSE_DB_SSLMODE=require`.
- A **phone** cannot run the project; use it only to read these guides.

## Part 10: The "ready to start" checklist

Tick every line before you begin the project work.

- [ ] `python --version` shows 3.11 or 3.12
- [ ] `(.venv)` appears in the terminal, and `pip list` shows pandas, SQLAlchemy and dbt-postgres
- [ ] Unit tests: `Ran 13 tests ... OK`
- [ ] pgAdmin opens, and the `retail_dw` database exists
- [ ] `git --version` works, and your first commit is on GitHub
- [ ] `.env` filled in and **not** shown by `git status`
- [ ] `python scripts/check_connection.py` prints both "ok" lines
- [ ] `dbt debug` ends with "All checks passed!"

## Part 11: Troubleshooting setup

| You see | Why | Fix |
|---|---|---|
| `'python' is not recognized` | Python not on PATH | Re-run the installer, choose Modify or Repair, tick Add to PATH; open a new terminal |
| `pip` not found | same | use `python -m pip ...` |
| `Activate.ps1 cannot be loaded ... disabled` | PowerShell policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `(.venv)` missing after reopening terminal | each terminal must activate | run `.venv\Scripts\Activate.ps1` |
| `error: Microsoft Visual C++ 14.0 required` while installing | a package tried to compile | use Python 3.11 or 3.12; psycopg2-binary has ready-made files for them |
| `No matching distribution found` | no internet, or very new Python | check network; install Python 3.12 |
| `psql` not recognized | PostgreSQL bin folder not on PATH | add it (Part 3), or just use pgAdmin |
| `password authentication failed for user "postgres"` | wrong password | use the password from the PostgreSQL install; reset it in pgAdmin if forgotten |
| `connection refused` on localhost:5432 | PostgreSQL not running or other port | Start, Services, start `postgresql-x64-<version>`; check the port in the installer notes |
| `database "retail_dw" does not exist` | not created | create it in pgAdmin (Part 3) |
| `Missing setting ...` | `.env` missing or a blank value | `copy .env.example .env` and fill it in |
| `check_connection` source fails | wrong portal credentials or network | recheck host, user, password; try another network |
| `dbt debug` cannot find profile | `profiles.yml` not in `.dbt` folder | redo Part 8 step 1; profile name must be `retail_dw` |
| `dbt deps` fails | no internet | retry on another network |
| `git push` rejected or asks for login | not signed in | sign in through the browser window; check the remote URL with `git remote -v` |
| `fatal: not a git repository` | wrong folder | `cd` into `retail-data-platform` |
| `.env` shows in `git status` | `.gitignore` missing or the file was already tracked | `git rm --cached .env`, confirm `.gitignore` lists `.env` |

## Part 12: Your daily routine

```
cd C:\Users\<you>\projects\retail-data-platform
.venv\Scripts\Activate.ps1
git pull                      # only if teammates push too
# ... work ...
git status
git add <files you changed>
git commit -m "Describe what you did"
git push
```

When setup is done, go on with the **Learning Guide, Part 3** (explore the source), then Part 4 and Part 5.
