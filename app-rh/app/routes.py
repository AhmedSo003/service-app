from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from . import db
from .models import Employee

main = Blueprint("main", __name__)


@main.route("/")
def home():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return render_template("index.html", employees=employees)


@main.route("/add-employee", methods=["POST"])
def add_employee():
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    position = request.form.get("position", "").strip()
    hire_date_raw = request.form.get("hire_date", "").strip()

    if not full_name or not email or not position or not hire_date_raw:
        flash("Tous les champs sont obligatoires.", "error")
        return redirect(url_for("main.home"))

    try:
        hire_date = datetime.strptime(hire_date_raw, "%Y-%m-%d").date()
    except ValueError:
        flash("La date doit être au format YYYY-MM-DD.", "error")
        return redirect(url_for("main.home"))

    existing_employee = Employee.query.filter_by(email=email).first()
    if existing_employee:
        flash("Cet email existe déjà.", "error")
        return redirect(url_for("main.home"))

    employee = Employee(
        full_name=full_name,
        email=email,
        position=position,
        hire_date=hire_date
    )

    db.session.add(employee)
    db.session.commit()

    flash("Employé ajouté avec succès.", "success")
    return redirect(url_for("main.home"))


@main.route("/delete-employee/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)

    db.session.delete(employee)
    db.session.commit()

    flash("Employé supprimé avec succès.", "success")
    return redirect(url_for("main.home"))


@main.route("/api/employees", methods=["GET"])
def api_employees():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return jsonify([employee.to_dict() for employee in employees])
