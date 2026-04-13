from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from . import db
from .models import Employee
from .auth import require_groups, get_current_user

main = Blueprint("main", __name__)

@main.route("/")
@require_groups("admins", "rh-users", "rh-editors")
def home():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return render_template("index.html", employees=employees, user=get_current_user())

@main.route("/add-employee", methods=["POST"])
@require_groups("admins", "rh-editors")
def add_employee():
    full_name = request.form.get("full_name", "").strip()
    position = request.form.get("position", "").strip()
    department = request.form.get("department", "").strip()
    hire_date_raw = request.form.get("hire_date", "").strip()

    if not full_name or not position or not department:
        flash("Tous les champs sont obligatoires.", "error")
        return redirect(url_for("main.home"))

    hire_date = None
    if hire_date_raw:
        try:
            hire_date = datetime.strptime(hire_date_raw, "%Y-%m-%d").date()
        except ValueError:
            flash("Format de date invalide.", "error")
            return redirect(url_for("main.home"))

    employee = Employee(
        full_name=full_name,
        position=position,
        department=department,
        hire_date=hire_date,
    )
    db.session.add(employee)
    db.session.commit()
    flash("Employé ajouté avec succès.", "success")
    return redirect(url_for("main.home"))

@main.route("/delete-employee/<int:employee_id>", methods=["POST"])
@require_groups("admins")
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    db.session.delete(employee)
    db.session.commit()
    flash("Employé supprimé avec succès.", "success")
    return redirect(url_for("main.home"))

@main.route("/api/employees", methods=["GET"])
@require_groups("admins", "rh-users", "rh-editors")
def api_employees():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return jsonify([employee.to_dict() for employee in employees])
