from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, Usuario, Materia, Tarefa

app = Flask(__name__)
app.secret_key = "studyflow123"
app.config.from_object(Config)

db.init_app(app)

# Cria as tabelas do banco de dados
with app.app_context():
    db.create_all()


# =======================
# Página Inicial
# =======================
@app.route("/")
def index():
    return render_template("index.html")


# =======================
# Dashboard
# =======================
@app.route("/dashboard")
def dashboard():

    total_materias = Materia.query.count()
    total_tarefas = Tarefa.query.count()
    tarefas_concluidas = Tarefa.query.filter_by(status="Concluída").count()
    tarefas_pendentes = Tarefa.query.filter_by(status="Pendente").count()

    return render_template(
        "dashboard.html",
        total_materias=total_materias,
        total_tarefas=total_tarefas,
        tarefas_concluidas=tarefas_concluidas,
        tarefas_pendentes=tarefas_pendentes
    )


# =======================
# Listar Matérias
# =======================
@app.route("/materias")
def materias():

    lista_materias = Materia.query.all()

    return render_template(
        "materias.html",
        materias=lista_materias
    )


# =======================
# Nova Matéria
# =======================
@app.route("/nova_materia", methods=["GET", "POST"])
def nova_materia():

    if request.method == "POST":

        nome = request.form["nome"]
        professor = request.form["professor"]

        materia = Materia(
            nome=nome,
            professor=professor
        )

        db.session.add(materia)
        db.session.commit()

        return redirect(url_for("materias"))

    return render_template("nova_materia.html")


# =======================
# Editar Matéria
# =======================
@app.route("/editar_materia/<int:id>", methods=["GET", "POST"])
def editar_materia(id):

    materia = Materia.query.get_or_404(id)

    if request.method == "POST":

        materia.nome = request.form["nome"]
        materia.professor = request.form["professor"]

        db.session.commit()

        return redirect(url_for("materias"))

    return render_template(
        "editar_materia.html",
        materia=materia
    )


# =======================
# Excluir Matéria
# =======================
@app.route("/excluir_materia/<int:id>")
def excluir_materia(id):

    materia = Materia.query.get_or_404(id)

    db.session.delete(materia)
    db.session.commit()

    return redirect(url_for("materias"))


# =======================
# Listar Tarefas
# =======================
@app.route("/tarefas")
def tarefas():

    lista_tarefas = Tarefa.query.all()

    return render_template(
        "tarefas.html",
        tarefas=lista_tarefas
    )


# =======================
# Nova Tarefa
# =======================
@app.route("/nova_tarefa", methods=["GET", "POST"])
def nova_tarefa():

    materias = Materia.query.all()

    if request.method == "POST":

        titulo = request.form["titulo"]
        status = request.form["status"]
        materia_id = request.form["materia"]

        tarefa = Tarefa(
            titulo=titulo,
            status=status,
            materia_id=materia_id
        )

        db.session.add(tarefa)
        db.session.commit()

        return redirect(url_for("tarefas"))

    return render_template(
        "nova_tarefa.html",
        materias=materias
    )


# =======================
# Editar Tarefa
# =======================
@app.route("/editar_tarefa/<int:id>", methods=["GET", "POST"])
def editar_tarefa(id):

    tarefa = Tarefa.query.get_or_404(id)
    materias = Materia.query.all()

    if request.method == "POST":

        tarefa.titulo = request.form["titulo"]
        tarefa.status = request.form["status"]
        tarefa.materia_id = request.form["materia"]

        db.session.commit()

        return redirect(url_for("tarefas"))

    return render_template(
        "editar_tarefa.html",
        tarefa=tarefa,
        materias=materias
    )


# =======================
# Excluir Tarefa
# =======================
@app.route("/excluir_tarefa/<int:id>")
def excluir_tarefa(id):

    tarefa = Tarefa.query.get_or_404(id)

    db.session.delete(tarefa)
    db.session.commit()

    return redirect(url_for("tarefas"))

# =======================
# Cadastro
# =======================
@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":

        nome = request.form["nome"]
        email = request.form["email"]
        senha = generate_password_hash(request.form["senha"])

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario:
            flash("E-mail já cadastrado!")
            return redirect(url_for("cadastro"))

        novo_usuario = Usuario(
            nome=nome,
            email=email,
            senha=senha
        )

        db.session.add(novo_usuario)
        db.session.commit()

        flash("Cadastro realizado com sucesso!")

        return redirect(url_for("login"))

    return render_template("cadastro.html")


# =======================
# Login
# =======================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        senha = request.form["senha"]

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.senha, senha):

            session["usuario"] = usuario.id

            return redirect(url_for("dashboard"))

        flash("E-mail ou senha incorretos!")

    return render_template("login.html")


# =======================
# Logout
# =======================
@app.route("/logout")
def logout():

    session.pop("usuario", None)

    return redirect(url_for("login"))


# =======================
# Executar Projeto
# =======================
if __name__ == "__main__":
    app.run(debug=True)