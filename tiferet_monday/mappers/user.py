"""Tiferet Monday User Mappers"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from ..domain.user import (
    AccountPlan,
    AccountProduct,
    Account,
    Team,
    PhotoUrl,
    User,
)

# *** mappers

# ** mapper: account_plan_monday_object
class AccountPlanMondayObject(AccountPlan, MondayObject):
    '''
    MondayObject for account plan payloads.
    '''

    pass

# ** mapper: account_product_monday_object
class AccountProductMondayObject(AccountProduct, MondayObject):
    '''
    MondayObject for account product payloads.
    '''

    pass

# ** mapper: account_monday_object
class AccountMondayObject(Account, MondayObject):
    '''
    MondayObject for account payloads.
    '''

    # * attribute: plan
    plan: Optional[AccountPlanMondayObject] = Field(
        default=None,
        description='The account plan.'
    )

    # * attribute: products
    products: Optional[List[AccountProductMondayObject]] = Field(
        default=None,
        description='The products installed on the account.'
    )

# ** mapper: team_monday_object
class TeamMondayObject(Team, MondayObject):
    '''
    MondayObject for team payloads.
    '''

    pass

# ** mapper: photo_url_monday_object
class PhotoUrlMondayObject(PhotoUrl, MondayObject):
    '''
    MondayObject for photo url payloads.
    '''

    pass

# ** mapper: user_monday_object
class UserMondayObject(User, MondayObject):
    '''
    MondayObject for user payloads.
    '''

    # * attribute: photo_url
    photo_url: Optional[PhotoUrlMondayObject] = Field(
        default=None,
        description='The user photo URLs by size.'
    )
