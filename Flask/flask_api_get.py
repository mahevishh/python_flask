from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/info", methods = ["GET"])
def info():
    data = {
        'name' : 'ayush',
        'age' : 18,
        'salary' : 10000
    }
    return jsonify(data),200

app.run(debug=True)