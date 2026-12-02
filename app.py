import os

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///recensement.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


class Admin(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Habitant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    prenom = db.Column(db.String(120), nullable=False)
    date_naissance = db.Column(db.String(10), nullable=False)
    sexe = db.Column(db.String(20), nullable=False)
    telephone = db.Column(db.String(30))
    quartier = db.Column(db.String(120), nullable=False)
    profession = db.Column(db.String(120))


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Admin, int(user_id))


def init_database():
    db.create_all()
    if not Admin.query.filter_by(username="admin").first():
        db.session.add(Admin(
            username="admin",
            password_hash=generate_password_hash(os.getenv("ADMIN_PASSWORD", "admin123")),
        ))
        db.session.commit()


@app.route("/")
def index():
    total = Habitant.query.count()
    hommes = Habitant.query.filter_by(sexe="Masculin").count()
    femmes = Habitant.query.filter_by(sexe="Féminin").count()
    quartiers = db.session.query(Habitant.quartier, db.func.count(Habitant.id)).group_by(Habitant.quartier).all()
    return render_template("index.html", total=total, hommes=hommes, femmes=femmes, quartiers=quartiers)


@app.route("/recensement", methods=["GET", "POST"])
def recensement():
    if request.method == "POST":
        required = ("nom", "prenom", "date_naissance", "sexe", "quartier")
        if any(not request.form.get(field, "").strip() for field in required):
            flash("Veuillez remplir tous les champs obligatoires.", "danger")
            return redirect(url_for("recensement"))

        habitant = Habitant(
            nom=request.form["nom"].strip(),
            prenom=request.form["prenom"].strip(),
            date_naissance=request.form["date_naissance"],
            sexe=request.form["sexe"],
            telephone=request.form.get("telephone", "").strip(),
            quartier=request.form["quartier"].strip(),
            profession=request.form.get("profession", "").strip(),
        )
        db.session.add(habitant)
        db.session.commit()
        flash("Le recensement a été enregistré avec succès.", "success")
        return redirect(url_for("index"))

    return render_template("recensement.html")


@app.route("/habitants")
@login_required
def habitants():
    recherche = request.args.get("q", "").strip()
    requete = Habitant.query
    if recherche:
        motif = f"%{recherche}%"
        requete = requete.filter(db.or_(
            Habitant.nom.ilike(motif),
            Habitant.prenom.ilike(motif),
            Habitant.quartier.ilike(motif),
        ))
    return render_template("habitants.html", habitants=requete.order_by(Habitant.id.desc()).all(), recherche=recherche)


@app.route("/habitants/<int:id>/supprimer", methods=["POST"])
@login_required
def supprimer_habitant(id):
    habitant = db.session.get(Habitant, id)
    if habitant:
        db.session.delete(habitant)
        db.session.commit()
        flash("Personne supprimée.", "success")
    return redirect(url_for("habitants"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        admin = Admin.query.filter_by(username=request.form.get("username", "").strip()).first()
        if admin and check_password_hash(admin.password_hash, request.form.get("password", "")):
            login_user(admin)
            return redirect(url_for("habitants"))
        flash("Identifiants incorrects.", "danger")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


with app.app_context():
    init_database()


if __name__ == "__main__":
    app.run(debug=True)
