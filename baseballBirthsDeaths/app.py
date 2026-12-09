from pathlib import Path
from flask import Flask, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select

app = Flask(__name__)

DB_DIR = Path(__file__).resolve().parent / "db"

# The database URI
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
    __tablename__= 'final6'
    
    id = db.Column(db.Integer, primary_key=True)
    year = db.Column(db.Integer)
    country = db.Column(db.String)
    count = db.Column(db.String)
    height = db.Column(db.Float)
    weight = db.Column(db.Float)

    def __repr__(self):
        return '<Graph %r>' % (self.name)

class BaseballDeath(db.Model):
    __bind_key__ = 'combined_db'
    __tablename__= 'final2'
    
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
        return '<BaseballDeath %r>' % (self.name)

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
        return '<Baseball %r>' % (self.name)

@app.route("/")
def home():
    """Render Home Page."""
    return render_template("index.html")

@app.route("/birthYear")
def stats_data():
    """Return player birthplace data."""

    results = (
        db.session.query(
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
        .filter(
            Baseball.BLat.is_not(None),
            Baseball.BLng.is_not(None),
            Baseball.BLat.between(-90, 90),
            Baseball.BLng.between(-180, 180),
        )
        .order_by(Baseball.birthYear.desc())
        .all()
    )

    return jsonify([list(row) for row in results])

@app.route("/deathYear")
def stats_data2():
    """Return deathYear"""
    #get entire table, and print everything using "results"
    #match return (result) with original csv to see if everything will print
    # Query for the necessary data
    results2 = db.session.query(BaseballDeath.birthYear, BaseballDeath.nameFirst, BaseballDeath.nameLast, 
        BaseballDeath.latitude, BaseballDeath.longitude, BaseballDeath.country_iso_code, BaseballDeath.deathYear,
        BaseballDeath.flags, BaseballDeath.deathCity, BaseballDeath.deathCountry).\
        order_by(BaseballDeath.deathYear.desc()).\
        limit(20000).all()
    
    return jsonify([list(row) for row in results2])

@app.route("/graph")
def graph_data():

    results3 = db.session.query(Graph.year, Graph.country, Graph.count, 
        Graph.height, Graph.weight).\
        order_by(Graph.count.desc()).\
        limit(300).all()

    return jsonify([list(row) for row in results3])

@app.route("/sources")
def sources():
    """Render Home Page."""
    return render_template("sources.html")


if __name__ == '__main__':
    app.run(debug=True)
