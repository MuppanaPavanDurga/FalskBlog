# Complete Guide: Free Cloud MySQL Database Setup & Render Deployment

This guide gives you a 100% free Cloud MySQL database setup (using **Aiven.io**, no credit card required) and steps to deploy your Flask Blog on **Render**.

---

## Part 1: Create a Free MySQL Database on Aiven (3 Minutes)

1. **Sign Up**: Go to [https://aiven.io/](https://aiven.io/) and click **Start Free**. Sign in using your **Google** or **GitHub** account (No credit card needed).
2. **Create Service**: Click **Create Service**.
3. **Select MySQL**: Choose **MySQL** as the database service.
4. **Select Free Plan**: Select the **Free Plan** ($0/month).
5. **Choose Cloud Provider & Region**: Choose AWS or GCP in any region close to you (e.g., Frankfurt or Virginia).
6. **Click Create**: Click **Create Service** at the bottom.
7. **Copy Your Credentials**: On your Aiven service dashboard under **Connection Information**, copy:
   - **Host** (e.g. `mysql-26a9a7-xxxx.aivencloud.com`)
   - **Port** (e.g. `11961` or `3306`)
   - **User** (e.g. `avnadmin`)
   - **Password** (Click *Show* to reveal)
   - **Database Name** (e.g. `defaultdb`)

---

## Part 2: Connect Database to Render Web Service (2 Minutes)

1. Open your **[Render Dashboard](https://dashboard.render.com/)**.
2. Click **New +** -> **Web Service**.
3. Connect your GitHub repository (`MuppanaPavanDurga/FalskBlog`).
4. Enter the build and start settings:
   - **Name**: `flask-blog`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: **Free**
5. Scroll down to **Environment Variables** (or click **Environment** tab) and add:

| Key | Value (from Aiven Dashboard) |
|---|---|
| `DB_HOST` | *(Paste Aiven Host)* |
| `DB_PORT` | *(Paste Aiven Port, e.g. 11961)* |
| `DB_USER` | `avnadmin` |
| `DB_PASSWORD` | *(Paste Aiven Password)* |
| `DB_NAME` | `defaultdb` |
| `SECRET_KEY` | `supersecretkey123` |

6. Click **Create Web Service**.

---

## Part 3: Automatic Database Initialization

When Render starts your app:
1. `app.py` connects to Aiven.
2. It automatically creates the `users` and `posts` tables in `defaultdb` if they don't exist yet!
3. Your live application URL will be ready at `https://flask-blog-xxxx.onrender.com`!
