# I imported hashlib to generate SHA-256 hashes for integrity verification
import hashlib

# I imported json to convert asset data into a string before hashing
import json

# I imported datetime to store when assets were created and updated
from datetime import datetime

# I imported my database object
from core.extensions import db


# This is my Asset model — it maps to the "assets" table
class Asset(db.Model):

    # I set the table name
    __tablename__ = "assets"

    # This is the unique ID for each asset
    id = db.Column(db.Integer, primary_key=True)

    # This stores the asset name — e.g. "Finance Server 01"
    asset_name = db.Column(db.String(120), nullable=False)

    # This connects the asset to its type — e.g. Laptop, Server
    asset_type_id = db.Column(db.Integer, db.ForeignKey("asset_types.id"), nullable=True)

    # This stores who the asset is assigned to
    assigned_to = db.Column(db.String(100), nullable=True)

    # This stores the asset status — e.g. Active, Inactive, Retired
    status = db.Column(db.String(50), default="Active")

    # This stores when the asset was purchased
    purchase_date = db.Column(db.Date, nullable=True)

    # This stores the sensitivity level — Low, Medium, High
    sensitivity = db.Column(db.String(20), nullable=False, default="Low")

    # This stores criticality — Low, Medium, High, Critical
    criticality = db.Column(db.String(20), nullable=False, default="Low")

    # This stores any extra notes about the asset
    description = db.Column(db.Text, nullable=True)

    # This stores compliance tags — e.g. "ISO27001,CBB"
    compliance_tags = db.Column(db.String(255), nullable=True)

    # This stores the CIA-based risk score calculated automatically
    risk_score = db.Column(db.Float, default=0.0)

    # This stores the risk level label — Low, Medium, High, Critical
    risk_level = db.Column(db.String(20), default="Low")

    # This stores the SHA-256 hash of the asset — used for integrity checking
    integrity_hash = db.Column(db.String(64), nullable=True)

    # This stores when the asset was first added
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # This updates automatically every time the asset is changed
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # This connects the asset to its log entries
    logs = db.relationship("AssetLog", backref="asset", lazy=True)

    # This connects the asset to its risk score history
    risk_scores = db.relationship("AssetRiskScore", backref="asset", lazy=True)

    # This method calculates the risk score based on sensitivity and criticality
    def calculate_risk(self):

        # I map text values to numbers so I can do math on them
        level_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}

        # I get the numeric value of sensitivity and criticality
        s = level_map.get(self.sensitivity, 1)
        c = level_map.get(self.criticality, 1)

        # I calculate the risk score — sensitivity counts more (60%)
        self.risk_score = round((s * 0.6) + (c * 0.4), 2)

        # I assign the risk level label based on the score
        if self.risk_score >= 3.0:
            self.risk_level = "Critical"
        elif self.risk_score >= 2.0:
            self.risk_level = "High"
        elif self.risk_score >= 1.5:
            self.risk_level = "Medium"
        else:
            self.risk_level = "Low"

    # This method builds the hash input from key asset fields
    def _hash_payload(self):

        # I put the important fields into a dictionary
        payload = {
            "asset_name": self.asset_name,
            "asset_type_id": self.asset_type_id,
            "assigned_to": self.assigned_to,
            "status": self.status,
            "sensitivity": self.sensitivity,
            "criticality": self.criticality,
            "compliance_tags": self.compliance_tags,
        }

        # I convert the dictionary to a sorted JSON string so the hash is consistent
        return json.dumps(payload, sort_keys=True)

    # This method generates a fresh SHA-256 hash from the current asset data
    def compute_hash(self):
        return hashlib.sha256(self._hash_payload().encode("utf-8")).hexdigest()

    # This method generates and stores the hash — I call this on create and update
    def set_integrity_hash(self):
        self.integrity_hash = self.compute_hash()

    # This method checks if the asset has been tampered with
    def verify_integrity(self):

        # I recompute the hash and compare it to the stored one
        # If they match, the asset is unchanged — if not, something changed
        return self.compute_hash() == self.integrity_hash

    # This returns the compliance tags as a clean list
    def get_compliance_list(self):
        if self.compliance_tags:
            return [tag.strip() for tag in self.compliance_tags.split(",")]
        return []

    # This is what Python shows when I print an Asset object
    def __repr__(self):
        return f"<Asset {self.asset_name} | Risk: {self.risk_score} | {self.risk_level}>"
