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
    produkter = hent_produkter()
    return render_template("orders.html", produkter=produkter)

@app.route("/order", methods=["POST"])
def lagre_bestilling():
    produkt_id = request.form.get("produkt_id", type=int)
    betalingsmetode = request.form.get("betalingsmetode")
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

        user_id = peker.lastrowid

        sql = "SELECT pris FROM produkter WHERE produkt_id = %s"
        peker.execute(sql, (produkt_id,))
        produkt = peker.fetchone()

        if not produkt:
            return "Produktet finnes ikke", 400

        sql = "INSERT INTO orders (user_id, produkt_id, betalingsmetode, pris_ved_kjop) VALUES (%s, %s, %s, %s)"
        verdier = (user_id, produkt_id, betalingsmetode, produkt["pris"])
        peker.execute(sql, verdier)
        order_id = peker.lastrowid
        forbindelse.commit()

        sql = (
            "SELECT o.order_id, u.navn, u.epost, p.produkt_navn, "
            "o.pris_ved_kjop, o.betalingsmetode, o.date_time "
            "FROM orders AS o "
            "JOIN `user` AS u ON o.user_id = u.user_id "
            "JOIN produkter AS p ON o.produkt_id = p.produkt_id "
            "WHERE o.order_id = %s"
        )
        peker.execute(sql, (order_id,))
        bestilling = peker.fetchone()

    return render_template("resultat.html", bestilling=bestilling)

@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)