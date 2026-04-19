# I imported my database object
from core.extensions import db


# This is my Role model — it maps to the "roles" table
class Role(db.Model):

    # I tell SQLAlchemy the table name
    __tablename__ = "roles"

    # This is the unique ID for each role
    id = db.Column(db.Integer, primary_key=True)

    # This is the role name — e.g. admin, auditor, viewer
    name = db.Column(db.String(50), unique=True, nullable=False)

    # This describes what the role can do
    description = db.Column(db.String(255), nullable=True)

    # This controls if this role can create new assets
    can_create = db.Column(db.Boolean, default=False)

    # This controls if this role can edit assets
    can_edit = db.Column(db.Boolean, default=False)

    # This controls if this role can delete assets
    can_delete = db.Column(db.Boolean, default=False)

    # This controls if this role can view audit logs
    can_view_logs = db.Column(db.Boolean, default=False)

    # This controls if this role can manage users
    can_manage_users = db.Column(db.Boolean, default=False)

    # This method seeds the three default roles into the database
    @staticmethod
    def seed_defaults():

        # I define the three roles and their permissions
        defaults = [
            {
                "name": "admin",
                "description": "Full access to everything",
                "can_create": True, "can_edit": True, "can_delete": True,
                "can_view_logs": True, "can_manage_users": True
            },
            {
                "name": "auditor",
                "description": "Can read assets and view logs",
                "can_create": False, "can_edit": False, "can_delete": False,
                "can_view_logs": True, "can_manage_users": False
            },
            {
                "name": "viewer",
                "description": "Can only view assets",
                "can_create": False, "can_edit": False, "can_delete": False,
                "can_view_logs": False, "can_manage_users": False
            },
        ]

        # I loop through each role and add it only if it doesn't already exist
        for r in defaults:
            if not Role.query.filter_by(name=r["name"]).first():
                db.session.add(Role(**r))

        # I save all the new roles to the database
        db.session.commit()

    # This is what Python shows when I print a Role object
    def __repr__(self):
        return f"<Role {self.name}>"
