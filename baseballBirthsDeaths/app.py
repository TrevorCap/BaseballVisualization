from pathlib import Path
from flask import Flask, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select

app = Flask(__name__)

DB_DIR = Path(__file__).resolve().parent / "db"

# Verify that the required databases exist.
for filename in (
    "data.sqlite",
    "baseballDeath.sqlite",
    "graphdb.sqlite",
):
    if not (DB_DIR / filename).is_file():
        raise FileNotFoundError(
            f"Required database not found: {DB_DIR / filename}"
        )

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{DB_DIR / 'data.sqlite'}"
)

app.config["SQLALCHEMY_BINDS"] = {
    "combined_db": f"sqlite:///{DB_DIR / 'baseballDeath.sqlite'}",
    "combined_db2": f"sqlite:///{DB_DIR / 'graphdb.sqlite'}",
}

db = SQLAlchemy(app)

# Create our database model

class Graph(db.Model):
    __bind_key__ = 'combined_db2'
    __tablename__ = 'final6'
    
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.Integer)
    country = db.Column(db.String)
    count = db.Column(db.Integer)
    height = db.Column(db.Float)
    weight = db.Column(db.Float)

    def __repr__(self):
        return f"<Graph year={self.year} country={self.country}>"

class BaseballDeath(db.Model):
    __bind_key__ = 'combined_db'
    __tablename__ = 'final2'
    
    id = db.Column(db.Integer, primary_key=True)
    birthYear = db.Column(db.Integer)
    nameFirst = db.Column(db.String)
    nameLast = db.Column(db.String)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    country_iso_code = db.Column(db.String)
    deathYear = db.Column(db.Integer)
    birthCity = db.Column(db.String)
    flags = db.Column(db.String)
    deathCity = db.Column(db.String)
    deathCountry = db.Column(db.String)

    def __repr__(self):
        return (
            f"<{type(self).__name__} "
            f"id={self.id} "
            f"player={self.nameFirst} {self.nameLast}>"
            )

class Baseball(db.Model):
    __tablename__ = 'deploy1'

    id = db.Column(db.Integer, primary_key=True)
    birthYear = db.Column(db.Integer)
    nameFirst = db.Column(db.String)
    nameLast = db.Column(db.String)
    BLat = db.Column(db.Float)
    BLng = db.Column(db.Float)
    birthCountry = db.Column(db.String)
    deathYear = db.Column(db.Integer)
    birthCity = db.Column(db.String)
    Flag = db.Column(db.String)
    # deathCity = db.Column(db.String)
    # deathCountry = db.Column(db.String)
    

    def __repr__(self):
        return (
            f"<{type(self).__name__} "
            f"id={self.id} "
            f"player={self.nameFirst} {self.nameLast}>"
            )

@app.route("/")
def home():
    """Render Home Page."""
    return render_template("index.html")

@app.route("/birthYear")
def stats_data():
    """Return player birthplace data."""

    stmt = (
        select(
            Baseball.birthYear,
            Baseball.nameFirst,
            Baseball.nameLast,
            Baseball.BLat,
            Baseball.BLng,
            Baseball.birthCountry,
            Baseball.deathYear,
            Baseball.birthCity,
            Baseball.Flag,
        )
        .where(
            Baseball.BLat.between(-90, 90),
            Baseball.BLng.between(-180, 180),
        )
        .order_by(Baseball.birthYear.desc())
    )

    results = db.session.execute(stmt).all()

    return jsonify([list(row) for row in results])

@app.route("/deathYear")
def stats_data2():
    """Return player death-place data."""

    stmt = (
        select(
            BaseballDeath.birthYear,
            BaseballDeath.nameFirst,
            BaseballDeath.nameLast,
            BaseballDeath.latitude,
            BaseballDeath.longitude,
            BaseballDeath.country_iso_code,
            BaseballDeath.deathYear,
            BaseballDeath.flags,
            BaseballDeath.deathCity,
            BaseballDeath.deathCountry,
        )
        .where(
            BaseballDeath.latitude.between(-90, 90),
            BaseballDeath.longitude.between(-180, 180),
        )
        .order_by(BaseballDeath.deathYear.desc())
        .limit(20000)
    )

    results = db.session.execute(stmt).all()

    return jsonify([list(row) for row in results])

@app.route("/graph")
def graph_data():
    """Return aggregated player height and weight data."""

    stmt = (
        select(
            Graph.year,
            Graph.country,
            Graph.count,
            Graph.height,
            Graph.weight,
        )
        .order_by(
            Graph.count.cast(db.Integer).desc()
        )
        .limit(300)
    )

    results = db.session.execute(stmt).all()

    return jsonify([list(row) for row in results])

@app.route("/sources")
def sources():
    """Render Home Page."""
    return render_template("sources.html")


if __name__ == '__main__':
    app.run()
