"""Tiferet Monday Asset Mappers"""

# *** imports

# ** core
from typing import Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from .user import UserMondayObject
from ..domain.asset import Asset

# *** mappers

# ** mapper: asset_monday_object
class AssetMondayObject(Asset, MondayObject):
    '''
    MondayObject for asset payloads.
    '''

    # * attribute: uploaded_by
    uploaded_by: Optional[UserMondayObject] = Field(
        default=None,
        description='The user who uploaded the asset.'
    )
