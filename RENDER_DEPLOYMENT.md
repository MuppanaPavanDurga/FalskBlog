# Step-by-Step Guide: Deploying Flask Blog to Render

This guide walks you through deploying your Flask Blog application to **Render** using a cloud MySQL database.

---

## Step 1: Push Your Project to GitHub

If you haven't pushed your code to GitHub yet, run the following commands in your project folder terminal:

```bash
git init
git add .
git commit -m "Prepare Flask Blog for Render deployment"
git branch -M main
```

Create a new repository on [GitHub](https://github.com/new), copy the repository URL, and run:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

---

## Step 2: Set Up a Free Cloud MySQL Database

Render offers free PostgreSQL databases natively, but since this app uses **MySQL**, you can connect it to a free cloud MySQL provider without changing any SQL code in your app.

### Recommended Free MySQL Providers:
1. **[Aiven.io](https://aiven.io/)** (Free 10GB MySQL service)
2. **[Clever Cloud](https://www.clever-cloud.com/)** (Free MySQL addon)
3. **[TiDB Cloud](https://tidbcloud.com/)** (Free MySQL-compatible database)

### After creating your MySQL database:
Note down the following credentials from your database dashboard:
- **Host** (e.g., `mysql-3a8xxxx-xxxx.aivencloud.com`)
- **Port** (e.g., `3306` or `11961`)
- **Username** (e.g., `avnadmin` or `pavan`)
- **Password** (e.g., `your_db_password`)
- **Database Name** (e.g., `defaultdb` or `student_db`)

---

## Step 3: Create a Web Service on Render

1. Go to [Render Dashboard](https://dashboard.render.com/).
2. Click **New +** -> Select **Web Service**.
3. Connect your **GitHub** account and choose your `FLASK_BLOG` repository.
4. Fill in the deployment details:
   - **Name**: `flask-blog` (or any custom name)
   - **Region**: Choose the closest location (e.g. Frankfurt, Oregon, Singapore)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: **Free**

---

## Step 4: Configure Environment Variables in Render

In the Render Web Service creation screen (or under **Environment** tab of your service), add the following environment variables:

| Key | Example Value | Description |
|---|---|---|
| `SECRET_KEY` | `supersecretkey123_change_this` | Flask session encryption key |
| `DB_HOST` | `mysql-xxxx.aivencloud.com` | Your Cloud MySQL Host |
| `DB_USER` | `avnadmin` | Your Cloud MySQL Username |
| `DB_PASSWORD` | `your_cloud_password` | Your Cloud MySQL Password |
| `DB_NAME` | `defaultdb` | Your Cloud MySQL Database Name |
| `DB_PORT` | `3306` (or `11961`) | Your Cloud MySQL Port |

*(Note: Render automatically provides the `PORT` variable so Gunicorn binds correctly).*

---

## Step 5: Deploy and Test

1. Click **Create Web Service** (or **Save Changes**).
2. Render will build and deploy your application.
3. On deployment, `app.py` will automatically create the `users` and `posts` tables in your cloud database if they don't exist yet!
4. Once deployment succeeds, click your Render URL (e.g. `https://flask-blog-xxxx.onrender.com`) to test your live blog!

---

## Quick Reference: Created Deployment Files

- **`Procfile`**: Specifies `web: gunicorn app:app` for Render.
- **`render.yaml`**: Render Blueprint configuration file.
- **`app.py`**: Updated to use Flask `g` context for database connections, auto-create tables, and listen on `$PORT`.
