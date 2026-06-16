from flask import Flask, render_template, request, redirect, session
from database import conectar, obtenerusuarios
from dashprincipal import creartablero

app = Flask(__name__)
app.secret_key = "secretico"

# ===================== Montar Dash sobre Flask =====================
creartablero(app)


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        usuario = obtenerusuarios(username)

        if usuario:
            if password == usuario["Password"]:
                session["username"] = usuario["Username"]
                session["rol"] = usuario["Rolusuario"]
                return redirect("/controlnotas/dashprincipal/")
            else:
                return "Contraseña incorrecta"
        else:
            return "Usuario no encontrado"

    return render_template("login.html")


@app.route("/controlnotas/dashprincipal/")
def dashprincipal():
    if "username" in session:
        return redirect("/dashprincipal/")
    return redirect("/")
if __name__ == "__main__":
    app.run(debug=True)