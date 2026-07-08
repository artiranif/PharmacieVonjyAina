import math
from flask import Blueprint, render_template, request, jsonify
from app.models.pharmacy import Pharmacy
from app.models.medication import PharmacyMedication

pharmacies_bp = Blueprint("pharmacies", __name__)


def _haversine_km(lat1, lon1, lat2, lon2):
    """Return distance in km between two GPS coordinates."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@pharmacies_bp.route("/")
def list_pharmacies():
    pharmacies = Pharmacy.query.all()
    return render_template("pharmacies/list.html", pharmacies=pharmacies)


@pharmacies_bp.route("/<int:pharmacy_id>")
def detail(pharmacy_id):
    pharmacy = Pharmacy.query.get_or_404(pharmacy_id)
    stock = (
        PharmacyMedication.query
        .filter_by(pharmacy_id=pharmacy_id)
        .join(PharmacyMedication.medication)
        .all()
    )
    return render_template("pharmacies/detail.html", pharmacy=pharmacy, stock=stock)


@pharmacies_bp.route("/api/all")
def api_all():
    """Return all pharmacies as JSON for the map."""
    pharmacies = Pharmacy.query.all()
    return jsonify([p.to_dict() for p in pharmacies])


@pharmacies_bp.route("/api/nearby")
def api_nearby():
    """Return pharmacies sorted by distance from user coordinates."""
    try:
        lat = float(request.args.get("lat", 0))
        lng = float(request.args.get("lng", 0))
    except ValueError:
        return jsonify({"error": "Coordonnées invalides"}), 400

    pharmacies = Pharmacy.query.all()
    result = []
    for p in pharmacies:
        dist = _haversine_km(lat, lng, p.latitude, p.longitude)
        data = p.to_dict()
        data["distance_km"] = round(dist, 2)
        result.append(data)

    result.sort(key=lambda x: x["distance_km"])
    return jsonify(result)
