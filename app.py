from flask import Flask, render_template, request
import pymysql


app = Flask(__name__)


def koble_til_database():
    forbindelse = pymysql.connect(
        host="localhost",
        port=3306,
        user="remoteuser",
        password="1234!",
        database="oppdrag1_db",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )
    return forbindelse

def hent_produkter():
    with (
        koble_til_database() as forbindelse,
        forbindelse.cursor() as peker,
    ):
        sql = "SELECT * FROM produkter ORDER BY produkt_id"
        peker.execute(sql)
        produktliste = peker.fetchall()

    return produktliste

@app.route("/")
def index():
    produkter = hent_produkter()

    return render_template(
        "index.html",
        produkter=produkter
    )


@app.route("/order")
def order():
    itemliste = ["mus", "iphone", "valve", "uno", "3ds"]
    return render_template("orders.html", itemliste=itemliste)


@app.route("/order", methods=["POST"])
def lagre_bestilling():
    produkt = request.form.get("produkt")
    items = request.form.get("items")
    navn = request.form.get("navn")
    email = request.form.get("email")
    pnummer = request.form.get("pnummer")

    with (
        koble_til_database() as forbindelse,
        forbindelse.cursor() as peker,
    ):
        sql = "INSERT INTO `user` (navn, epost, pnummer) VALUES (%s, %s, %s)"
        verdier = (navn, email, pnummer)
        peker.execute(sql, verdier)
        forbindelse.commit()

    return render_template(
        "resultat.html",
        items=items,
        produkt=produkt,
        navn=navn,
        pnummer=pnummer,
        email=email,
    )


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)