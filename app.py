from flask import Flask, request, render_template, url_for, redirect, flash, session, g
import os
import mysql.connector

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "mysecretkey")

def get_db():
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "pavan"),
            password=os.environ.get("DB_PASSWORD", "pavan"),
            database=os.environ.get("DB_NAME", "student_db"),
            port=int(os.environ.get("DB_PORT", "3306")),
            autocommit=True
        )
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None and db.is_connected():
        db.close()

def get_cursor():
    db = get_db()
    return db.cursor(buffered=True)

def init_db():
    """Initializes tables automatically if they do not exist."""
    try:
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "pavan"),
            password=os.environ.get("DB_PASSWORD", "pavan"),
            database=os.environ.get("DB_NAME", "student_db"),
            port=int(os.environ.get("DB_PORT", "3306")),
            autocommit=True
        )
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            name VARCHAR(255),
            username VARCHAR(255) PRIMARY KEY,
            password VARCHAR(255)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255),
            content TEXT,
            username VARCHAR(255)
        );
        """)
        cursor.close()
        conn.close()
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Database auto-initialization check skipped/warning: {e}")

# Run table auto-creation check on startup
init_db()

@app.route("/")
def home():
    return render_template("Home.html")

@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        cursor = get_cursor()
        query = "select * from users where username = %s"
        cursor.execute(query, (username,))
        users = cursor.fetchall()
        
        if users:
            flash("username is Used by another one")
            return redirect(url_for("register"))

        query = "insert into users (name, username, password) values(%s, %s, %s)"
        values = (fullname, username, password)
        cursor.execute(query, values)
        get_db().commit()
        print("Data Saved Successfully")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor = get_cursor()
        query = """
        SELECT username, password
        FROM users
        WHERE username = %s
        """
        cursor.execute(query, (username,))
        user = cursor.fetchone()

        if not user:
            flash("User Not Registered. Please Register First.")
            return redirect(url_for("login"))

        if user[0] == "admin@gmail.com" and user[1] == password:
            session["username"] = username
            return redirect(url_for("admindashboard"))

        if user[1] == password:
            session["username"] = username
            return redirect(url_for("dashboard"))
        
        flash("Entered Details are Not Correct.")
        return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/profile")
def profile():
    username = session.get("username")
    if username:
        cursor = get_cursor()
        query = "select id, title, content, username from posts where username = %s"
        cursor.execute(query, (username,))
        Posts = cursor.fetchall()
        return render_template("profile.html", userPosts=Posts)
    return redirect(url_for("home"))

@app.route("/dashboard")
def dashboard():
    username = session.get("username")
    if username:
        return render_template("dashboard.html")
    return redirect(url_for("home"))

@app.route("/admindashboard", methods=["POST", "GET"])
def admindashboard():
    username = session.get("username")
    if username and username == "admin@gmail.com":
        cursor = get_cursor()
        query = "select * from users"
        cursor.execute(query)
        users = cursor.fetchall()
        return render_template("admindashboard.html", users=users)
    return redirect(url_for("home"))

@app.route("/adduser", methods=["POST"])
def adduser():
    user = session.get("username")
    if user == "admin@gmail.com":
        fullname = request.form["fullname"]
        username = request.form["username"]
        password = request.form["password"]

        cursor = get_cursor()
        query = "select * from users where username = %s"
        cursor.execute(query, (username,))
        users = cursor.fetchall()

        if users:
            flash("username is Taken By another one.")
            return redirect(url_for("admindashboard"))

        query = "insert into users(name, username, password) values (%s, %s, %s)"
        cursor.execute(query, (fullname, username, password))
        get_db().commit()
        flash("User Added Successfully")
        return redirect(url_for('admindashboard'))
    return redirect(url_for("home"))

@app.route("/deluser/<username>")
def deluser(username):
    user = session.get("username")
    if user == "admin@gmail.com":
        cursor = get_cursor()
        query = "delete from users where username = %s"
        cursor.execute(query, (username,))
        get_db().commit()
        flash("User Deleted Successfully")
        return redirect(url_for("admindashboard"))
    return redirect(url_for("home"))

@app.route("/posts")
def posts():
    page = int(request.args.get("page", 1))
    limit = 3
    offset = (page - 1) * limit
    filter = request.args.get("filter")
    keyword = request.args.get("keyword")

    cursor = get_cursor()
    if keyword:
        search = f"%{keyword}%"
        if filter == "author":
            query = "select title, content, username from posts where username like %s limit %s offset %s"
            cursor.execute(query, (search, limit, offset))
            posts = cursor.fetchall()
        elif filter == "title":
            query = "select title, content, username from posts where title like %s limit %s offset %s"
            cursor.execute(query, (search, limit, offset))
            posts = cursor.fetchall()
        elif filter == "content":
            query = "select title, content, username from posts where content like %s limit %s offset %s"
            cursor.execute(query, (search, limit, offset))
            posts = cursor.fetchall()
        else:
            query = "select title, content, username from posts where username like %s or title like %s or content like %s limit %s offset %s"            
            cursor.execute(query, (search, search, search, limit, offset))
            posts = cursor.fetchall()
        return render_template("posts.html", page=page, posts=posts, keyword=keyword, filter=filter)

    query = "select title, content, username from posts limit %s offset %s"
    cursor.execute(query, (limit, offset))
    posts = cursor.fetchall()
    return render_template("posts.html", page=page, posts=posts, keyword=keyword, filter=filter)

@app.route("/createpost", methods=["POST", "GET"])
def createpost():
    username = session.get("username")
    if username:
        if request.method == "POST":
            title = request.form["title"]
            content = request.form["content"]

            cursor = get_cursor()
            query = "insert into posts(username, title, content) values(%s, %s, %s)"
            cursor.execute(query, (username, title, content))
            get_db().commit()
            flash("Post Created Successfully")
            return redirect(url_for("createpost"))
        return render_template("createpost.html")
    return redirect(url_for("home"))

@app.route("/deletepost/<int:postid>")
def deletepost(postid):
    user = session.get("username")
    if user:
        cursor = get_cursor()
        query = "delete from posts where id = %s"
        cursor.execute(query, (postid,))
        get_db().commit()
        return redirect(url_for("profile"))
    return redirect(url_for("profile"))

@app.route("/editpost/<int:postid>", methods=["GET", "POST"])
def editpost(postid):
    user = session.get("username")
    if user:
        cursor = get_cursor()
        if request.method == "GET":
            query = "select title, content from posts where id = %s"
            cursor.execute(query, (postid,))
            post = cursor.fetchone()
            if post:
                title = post[0]
                content = post[1]
                return render_template("updatepost.html", title=title, content=content)
            return redirect(url_for("profile"))
        
        elif request.method == "POST":
            title = request.form["title"]
            content = request.form["content"]

            query = "update posts set title = %s where id = %s"
            cursor.execute(query, (title, postid))

            query = "update posts set content = %s where id = %s"
            cursor.execute(query, (content, postid))
            get_db().commit()

            return redirect(url_for("profile"))
    return redirect(url_for("profile"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)