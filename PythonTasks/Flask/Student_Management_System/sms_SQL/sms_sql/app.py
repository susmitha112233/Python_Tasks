from flask import Flask, render_template

app = Flask(__name__)


@app.route('/')
def index():
    """Render the main UI for the Student Management System."""
    return render_template('index.html')


if __name__ == '__main__':
    # Presentation layer on port 5001
    app.run(port=5001, debug=True)
