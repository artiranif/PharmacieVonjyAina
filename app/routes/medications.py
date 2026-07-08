from flask import Blueprint, render_template, request, jsonify
from app.models.medication import Medication, PharmacyMedication

medications_bp = Blueprint("medications", __name__)


@medications_bp.route("/")
def list_medications():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    meds_query = Medication.query
    if query:
        meds_query = meds_query.filter(Medication.name.ilike(f"%{query}%"))
    if category:
        meds_query = meds_query.filter(Medication.category == category)

    medications = meds_query.order_by(Medication.name).all()
    categories = [r[0] for r in Medication.query.with_entities(Medication.category).distinct().all() if r[0]]

    return render_template(
        "medications/list.html",
        medications=medications,
        categories=categories,
        query=query,
        selected_category=category,
    )


@medications_bp.route("/<int:medication_id>")
def detail(medication_id):
    medication = Medication.query.get_or_404(medication_id)
    stock = (
        PharmacyMedication.query
        .filter_by(medication_id=medication_id, in_stock=True)
        .join(PharmacyMedication.pharmacy)
        .all()
    )
    return render_template("medications/detail.html", medication=medication, stock=stock)


@medications_bp.route("/api/search")
def api_search():
    """JSON search endpoint."""
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])
    results = (
        Medication.query
        .filter(Medication.name.ilike(f"%{q}%"))
        .limit(10)
        .all()
    )
    return jsonify([m.to_dict() for m in results])


@medications_bp.route("/api/<int:medication_id>/pharmacies")
def api_pharmacies_for_med(medication_id):
    """Return all pharmacies that have a given medication in stock."""
    stock = (
        PharmacyMedication.query
        .filter_by(medication_id=medication_id, in_stock=True)
        .all()
    )
    return jsonify([s.to_dict() for s in stock])
