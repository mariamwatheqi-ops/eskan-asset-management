# I imported my database object
from core.extensions import db


# This is my AssetType model — it maps to the "asset_types" table
class AssetType(db.Model):

    # I set the table name
    __tablename__ = "asset_types"

    # This is the unique ID for each asset type
    id = db.Column(db.Integer, primary_key=True)

    # This is the name of the asset type — e.g. Laptop, Server, Router
    name = db.Column(db.String(100), unique=True, nullable=False)

    # This describes the asset type
    description = db.Column(db.String(255), nullable=True)

    # This connects asset types to their assets
    assets = db.relationship("Asset", backref="asset_type", lazy=True)

    # This method seeds default asset types into the database
    @staticmethod
    def seed_defaults():

        # I list the common IT asset types used in a bank
        defaults = [
            ("Laptop", "Portable computers for staff"),
            ("Desktop", "Stationary workstations"),
            ("Server", "Physical or virtual servers"),
            ("Router", "Network routing devices"),
            ("Firewall", "Network security appliances"),
            ("Switch", "Network switching devices"),
            ("Mobile Device", "Smartphones and tablets"),
            ("Printer", "Printing devices"),
            ("Storage Device", "NAS, SAN, external drives"),
            ("Other", "Anything not listed above"),
        ]

        # I add each type only if it does not already exist
        for name, desc in defaults:
            if not AssetType.query.filter_by(name=name).first():
                db.session.add(AssetType(name=name, description=desc))

        # I save them all to the database
        db.session.commit()

    # This is what Python shows when I print an AssetType object
    def __repr__(self):
        return f"<AssetType {self.name}>"
