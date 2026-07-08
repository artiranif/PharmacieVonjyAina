from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
login_manager.login_message_category = "warning"


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from app.routes.auth import auth_bp
    from app.routes.pharmacies import pharmacies_bp
    from app.routes.medications import medications_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(pharmacies_bp, url_prefix="/pharmacies")
    app.register_blueprint(medications_bp, url_prefix="/medications")

    with app.app_context():
        db.create_all()
        _seed_data()

    return app


def _seed_data():
    """Insert sample data if the database is empty."""
    from app.models.pharmacy import Pharmacy
    from app.models.medication import Medication, PharmacyMedication

    if Pharmacy.query.first():
        return

    pharmacies = [
        Pharmacy(
            name="Pharmacie Centrale Antananarivo",
            address="Analakely, Antananarivo 101",
            phone="+261 20 22 123 45",
            latitude=-18.9137,
            longitude=47.5361,
            opening_hours="Lun-Sam 07h-19h",
        ),
        Pharmacy(
            name="Pharmacie Tana City",
            address="Avenue de l'Indépendance, Antananarivo",
            phone="+261 20 22 678 90",
            latitude=-18.9100,
            longitude=47.5388,
            opening_hours="Lun-Dim 07h-21h",
        ),
        Pharmacy(
            name="Pharmacie Behoririka",
            address="Behoririka, Antananarivo",
            phone="+261 20 22 345 67",
            latitude=-18.9200,
            longitude=47.5300,
            opening_hours="Lun-Sam 08h-18h",
        ),
        Pharmacy(
            name="Pharmacie Isotry",
            address="Isotry, Antananarivo",
            phone="+261 20 22 987 65",
            latitude=-18.9050,
            longitude=47.5250,
            opening_hours="Lun-Ven 07h30-18h30",
        ),
        Pharmacy(
            name="Pharmacie Soanierana",
            address="Soanierana, Antananarivo",
            phone="+261 20 22 111 22",
            latitude=-18.9300,
            longitude=47.5420,
            opening_hours="Lun-Sam 07h-20h",
        ),
    ]

    medications = [
        Medication(name="Paracétamol 500mg", description="Antalgique et antipyrétique", category="Antalgique", requires_prescription=False),
        Medication(name="Amoxicilline 500mg", description="Antibiotique à large spectre", category="Antibiotique", requires_prescription=True),
        Medication(name="Ibuprofène 400mg", description="Anti-inflammatoire non stéroïdien", category="Anti-inflammatoire", requires_prescription=False),
        Medication(name="Métronidazole 250mg", description="Antibiotique et antiparasitaire", category="Antibiotique", requires_prescription=True),
        Medication(name="Cotrimoxazole 480mg", description="Antibiotique combiné", category="Antibiotique", requires_prescription=True),
        Medication(name="Salbutamol 2mg", description="Bronchodilatateur", category="Respiratoire", requires_prescription=True),
        Medication(name="Oméprazole 20mg", description="Inhibiteur de la pompe à protons", category="Digestif", requires_prescription=False),
        Medication(name="Chloroquine 100mg", description="Antipaludéen", category="Antiparasitaire", requires_prescription=True),
        Medication(name="Vitamine C 500mg", description="Supplément vitaminique", category="Vitamine", requires_prescription=False),
        Medication(name="Zinc 20mg", description="Supplément minéral", category="Vitamine", requires_prescription=False),
    ]

    from app import db
    db.session.add_all(pharmacies)
    db.session.add_all(medications)
    db.session.flush()

    import itertools, random
    for pharmacy, medication in itertools.product(pharmacies, medications):
        pm = PharmacyMedication(
            pharmacy_id=pharmacy.id,
            medication_id=medication.id,
            price=round(random.uniform(500, 15000), 0),
            quantity=random.randint(0, 100),
            in_stock=random.choice([True, True, True, False]),
        )
        db.session.add(pm)

    db.session.commit()
