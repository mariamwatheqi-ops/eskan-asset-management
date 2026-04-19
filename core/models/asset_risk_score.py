# I imported datetime to record when the score was calculated
from datetime import datetime

# I imported my database object
from core.extensions import db


# This is my AssetRiskScore model — it maps to the "asset_risk_scores" table
# I use this to store a history of every risk calculation for each asset
class AssetRiskScore(db.Model):

    # I set the table name
    __tablename__ = "asset_risk_scores"

    # This is the unique ID for each score record
    id = db.Column(db.Integer, primary_key=True)

    # This links the score to its asset
    asset_id = db.Column(db.Integer, db.ForeignKey("assets.id"), nullable=False)

    # This stores who triggered the score calculation
    calculated_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    # This stores the sensitivity value at time of calculation
    sensitivity = db.Column(db.String(20), nullable=False)

    # This stores the criticality value at time of calculation
    criticality = db.Column(db.String(20), nullable=False)

    # This stores the calculated risk score number
    risk_score = db.Column(db.Float, nullable=False)

    # This stores the risk level label — Low, Medium, High, Critical
    risk_level = db.Column(db.String(20), nullable=False)

    # This stores the integrity hash at time of calculation
    integrity_hash = db.Column(db.String(64), nullable=True)

    # This records when this score was calculated
    calculated_at = db.Column(db.DateTime, default=datetime.utcnow)

    # This is what Python shows when I print an AssetRiskScore object
    def __repr__(self):
        return f"<AssetRiskScore asset={self.asset_id} score={self.risk_score} level={self.risk_level}>"
