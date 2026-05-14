from flask import Flask, request, render_template_string
import sqlite3
import math

app = Flask(__name__)

# Vulnerability: Hardcoded secret
app.secret_key = "super-secret-dev-key"

# Create database
conn = sqlite3.connect('distance.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    point1 TEXT,
    point2 TEXT,
    distance TEXT
)
''')
conn.commit()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Distance Calculator</title>
</head>
<body>
    <h1>Distance Calculator</h1>

    <form method="POST">
        <label>X1:</label>
        <input type="text" name="x1"><br><br>

        <label>Y1:</label>
        <input type="text" name="y1"><br><br>

        <label>X2:</label>
        <input type="text" name="x2"><br><br>

        <label>Y2:</label>
        <input type="text" name="y2"><br><br>

        <button type="submit">Calculate</button>
    </form>

    {% if result %}
        <h2>Distance: {{ result }}</h2>
    {% endif %}

    <!-- Vulnerability: Reflected XSS -->
    <div>
        You searched for: {{ raw_input|safe }}
    </div>

    <h2>History</h2>
    <ul>
    {% for row in history %}
        <li>{{ row }}</li>
    {% endfor %}
    </ul>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    result = None
    raw_input = ""

    if request.method == 'POST':
        x1 = request.form.get('x1')
        y1 = request.form.get('y1')
        x2 = request.form.get('x2')
        y2 = request.form.get('y2')

        raw_input = f"{x1}, {y1}, {x2}, {y2}"

        try:
            # No validation
            distance = math.sqrt(
                (float(x2) - float(x1))**2 +
                (float(y2) - float(y1))**2
            )

            result = str(distance)

            # Vulnerability: SQL Injection
            query = f"INSERT INTO history(point1, point2, distance) VALUES('{x1},{y1}', '{x2},{y2}', '{distance}')"
            cursor.execute(query)
            conn.commit()

        except Exception as e:
            result = str(e)

    # Vulnerability: Unsafe query construction
    search = request.args.get('search', '')
    query = f"SELECT * FROM history WHERE point1 LIKE '%{search}%'"

    try:
        history = cursor.execute(query).fetchall()
    except:
        history = []

    return render_template_string(
        HTML_TEMPLATE,
        result=result,
        raw_input=raw_input,
        history=history
    )

if __name__ == '__main__':
    # Vulnerability: Debug mode enabled
    app.run(host='0.0.0.0', port=5000, debug=True)
