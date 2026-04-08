from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from . import db
from .models import Project

main = Blueprint("main", __name__)


@main.route("/")
def home():
    projects = Project.query.order_by(Project.id.desc()).all()
    return render_template("index.html", projects=projects)


@main.route("/add-project", methods=["POST"])
def add_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    status = request.form.get("status", "En attente").strip()

    if not title or not description:
        flash("Le titre et la description sont obligatoires.", "error")
        return redirect(url_for("main.home"))

    project = Project(title=title, description=description, status=status)
    db.session.add(project)
    db.session.commit()

    flash("Projet ajouté avec succès.", "success")
    return redirect(url_for("main.home"))


@main.route("/delete-project/<int:project_id>", methods=["POST"])
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)

    db.session.delete(project)
    db.session.commit()

    flash("Projet supprimé avec succès.", "success")
    return redirect(url_for("main.home"))


@main.route("/api/projects", methods=["GET"])
def api_projects():
    projects = Project.query.order_by(Project.id.desc()).all()
    return jsonify([project.to_dict() for project in projects])
