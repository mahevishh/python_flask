from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# HTML Form (served by Flask)
form_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Add Numbers</title>
</head>
<body>
    <h2>Add Two Numbers</h2>
    <form action="/add" method="POST">
        <label>A:</label>
        <input type="number" name="a" required><br><br>

        <label>B:</label>
        <input type="number" name="b" required><br><br>

        <button type="submit">Add</button>
    </form>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(form_html)


# POST route for the form
@app.route("/add", methods=["POST"])
def add_numbers():
    # get values from form (NOT JSON)
    a = int(request.form.get("a"))
    b = int(request.form.get("b"))

    result = a + b

    return f"<h2>Result: {result}</h2>"
    

if __name__ == "__main__":
    app.run(debug=True)
