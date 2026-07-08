from app import db


class Medication(db.Model):
    __tablename__ = "medications"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(80), nullable=True)
    requires_prescription = db.Column(db.Boolean, default=False)

    stock = db.relationship("PharmacyMedication", back_populates="medication", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "requires_prescription": self.requires_prescription,
        }

    def __repr__(self):
        return f"<Medication {self.name}>"


class PharmacyMedication(db.Model):
    __tablename__ = "pharmacy_medications"

    id = db.Column(db.Integer, primary_key=True)
    pharmacy_id = db.Column(db.Integer, db.ForeignKey("pharmacies.id"), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey("medications.id"), nullable=False)
    price = db.Column(db.Float, nullable=False, default=0.0)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    in_stock = db.Column(db.Boolean, default=True)

    pharmacy = db.relationship("Pharmacy", back_populates="stock")
    medication = db.relationship("Medication", back_populates="stock")

    def to_dict(self):
        return {
            "pharmacy_id": self.pharmacy_id,
            "pharmacy_name": self.pharmacy.name,
            "pharmacy_address": self.pharmacy.address,
            "pharmacy_phone": self.pharmacy.phone,
            "pharmacy_lat": self.pharmacy.latitude,
            "pharmacy_lng": self.pharmacy.longitude,
            "medication_id": self.medication_id,
            "medication_name": self.medication.name,
            "price": self.price,
            "quantity": self.quantity,
            "in_stock": self.in_stock,
        }
