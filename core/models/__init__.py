# I import all my models here so SQLAlchemy sees them and creates the tables

# I import the User model
from core.models.user import User

# I import the Role model
from core.models.role import Role

# I import the AssetType model
from core.models.asset_type import AssetType

# I import the Asset model
from core.models.asset import Asset

# I import the RiskRule model
from core.models.risk_rule import RiskRule

# I import the AssetRiskScore model
from core.models.asset_risk_score import AssetRiskScore

# I import both log models
from core.models.log import AssetLog, LoginLog

# I import the SecurityAlert model
from core.models.security_alert import SecurityAlert
