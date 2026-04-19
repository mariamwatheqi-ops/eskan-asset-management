# I imported my database object
from core.extensions import db


# This is my RiskRule model — it maps to the "risk_rules" table
class RiskRule(db.Model):

    # I set the table name
    __tablename__ = "risk_rules"

    # This is the unique ID for each rule
    id = db.Column(db.Integer, primary_key=True)

    # This is the name of the rule — e.g. "High Sensitivity Rule"
    rule_name = db.Column(db.String(120), nullable=False)

    # This describes what the rule does
    description = db.Column(db.Text, nullable=True)

    # This is which CIA dimension this rule affects — sensitivity, criticality, or exposure
    dimension = db.Column(db.String(20), nullable=False)

    # This is how much weight this rule adds to the risk score
    weight = db.Column(db.Float, nullable=False, default=0.1)

    # This lets me disable a rule without deleting it
    is_active = db.Column(db.Boolean, default=True)

    # This is what Python shows when I print a RiskRule object
    def __repr__(self):
        return f"<RiskRule {self.rule_name} | {self.dimension} | weight={self.weight}>"
