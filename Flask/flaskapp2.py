from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/hello")
def hello():
    return "Hello! This is a new route."

@app.route("/user/<name>")
def user(name):
    return f"Welcome, {name}!"

if __name__ == "__main__":
    app.run(debug=True)
