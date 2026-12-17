from flask import render_template


def register(app):
    """Every page of the app."""

    @app.get("/")
    def index():
        return render_template("home.html")
