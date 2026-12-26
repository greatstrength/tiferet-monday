"""Tiferet Monday User Domain Objects"""

# *** imports

# ** core
from typing import Optional, List

# ** infra
from pydantic import Field, model_validator

# ** app
from .settings import MondayDomainObject


# *** models

# ** model: account_plan
class AccountPlan(MondayDomainObject):
    '''
    Represents the plan of a Monday.com account.
    '''

    # * attribute: max_users
    max_users: Optional[int] = Field(
        default=None,
        description='The maximum number of users allowed by the plan.'
    )

    # * attribute: period
    period: Optional[str] = Field(
        default=None,
        description='The billing period of the plan.'
    )

    # * attribute: tier
    tier: Optional[str] = Field(
        default=None,
        description='The tier of the plan.'
    )

    # * attribute: version
    version: Optional[int] = Field(
        default=None,
        description='The version of the plan.'
    )


# ** model: account_product
class AccountProduct(MondayDomainObject):
    '''
    Represents a product installed on a Monday.com account.
    '''

    # * attribute: id
    id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the account product.'
    )

    # * attribute: kind
    kind: Optional[str] = Field(
        default=None,
        description='The kind of the account product.'
    )

    # * attribute: tier
    tier: Optional[str] = Field(
        default=None,
        description='The tier of the account product.'
    )

    # * attribute: default_workspace_id
    default_workspace_id: Optional[str] = Field(
        default=None,
        description='The default workspace ID of the account product.'
    )


# ** model: account
class Account(MondayDomainObject):
    '''
    Represents a Monday.com account.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the account.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the account.'
    )

    # * attribute: slug
    slug: Optional[str] = Field(
        default=None,
        description='The account slug.'
    )

    # * attribute: tier
    tier: Optional[str] = Field(
        default=None,
        description='The account tier.'
    )

    # * attribute: show_timeline_weekends
    show_timeline_weekends: Optional[bool] = Field(
        default=None,
        description='Whether weekends are shown in the timeline.'
    )

    # * attribute: country_code
    country_code: Optional[str] = Field(
        default=None,
        description='The account country code (ISO3166).'
    )

    # * attribute: logo
    logo: Optional[str] = Field(
        default=None,
        description='The account logo URL.'
    )

    # * attribute: active_members_count
    active_members_count: Optional[int] = Field(
        default=None,
        description='The number of active members in the account.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the account.'
    )

    # * attribute: first_day_of_the_week
    first_day_of_the_week: Optional[str] = Field(
        default=None,
        description='The first day of the week for the account (monday / sunday).'
    )

    # * attribute: sign_up_product_kind
    sign_up_product_kind: Optional[str] = Field(
        default=None,
        description='The product kind the account signed up with.'
    )

    # * attribute: is_during_trial
    is_during_trial: Optional[bool] = Field(
        default=None,
        description='Whether the account is currently in a trial period.'
    )

    # * attribute: is_trial_expired
    is_trial_expired: Optional[bool] = Field(
        default=None,
        description='Whether the account trial has expired.'
    )

    # * attribute: plan
    plan: Optional[AccountPlan] = Field(
        default=None,
        description='The account plan.'
    )

    # * attribute: products
    products: Optional[List[AccountProduct]] = Field(
        default=None,
        description='The products installed on the account.'
    )


# ** model: team
class Team(MondayDomainObject):
    '''
    Represents a team in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the team.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the team.'
    )

    # * attribute: picture_url
    picture_url: Optional[str] = Field(
        default=None,
        description='The team picture URL.'
    )



# ** model: photo_url
class PhotoUrl(MondayDomainObject):
    '''
    Represents the photo URLs of a Monday.com user by size.
    '''

    # * attribute: original
    original: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in original size.'
    )

    # * attribute: small
    small: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in small size.'
    )

    # * attribute: thumb
    thumb: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in thumbnail size.'
    )

    # * attribute: thumb_small
    thumb_small: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in small thumbnail size.'
    )

    # * attribute: tiny
    tiny: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in tiny size.'
    )


# ** model: user
class User(MondayDomainObject):
    '''
    Represents a user in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the user.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The user name.'
    )

    # * attribute: email
    email: Optional[str] = Field(
        default=None,
        description='The user email address.'
    )

    # * attribute: phone
    phone: Optional[str] = Field(
        default=None,
        description='The user phone number.'
    )

    # * attribute: mobile_phone
    mobile_phone: Optional[str] = Field(
        default=None,
        description='The user mobile phone number.'
    )

    # * attribute: photo_url
    photo_url: Optional[PhotoUrl] = Field(
        default=None,
        description='The user photo URLs by size.'
    )

    # * attribute: photo_original
    photo_original: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in original size. Populated from photo_url.original when photo_url is provided.'
    )

    # * attribute: photo_thumb
    photo_thumb: Optional[str] = Field(
        default=None,
        description='The URL of the user photo in thumbnail size. Populated from photo_url.thumb when photo_url is provided.'
    )

    # * attribute: title
    title: Optional[str] = Field(
        default=None,
        description='The user title.'
    )

    # * attribute: birthday
    birthday: Optional[str] = Field(
        default=None,
        description='The user birthday (YYYY-MM-DD).'
    )

    # * attribute: country_code
    country_code: Optional[str] = Field(
        default=None,
        description='The user country code.'
    )

    # * attribute: location
    location: Optional[str] = Field(
        default=None,
        description='The user location.'
    )

    # * attribute: time_zone_identifier
    time_zone_identifier: Optional[str] = Field(
        default=None,
        description='The user timezone identifier.'
    )

    # * attribute: is_guest
    is_guest: Optional[bool] = Field(
        default=None,
        description='Whether the user is a guest.'
    )

    # * attribute: is_admin
    is_admin: Optional[bool] = Field(
        default=None,
        description='Whether the user is an admin.'
    )

    # * attribute: is_view_only
    is_view_only: Optional[bool] = Field(
        default=None,
        description='Whether the user is view-only.'
    )

    # * attribute: is_pending
    is_pending: Optional[bool] = Field(
        default=None,
        description='Whether the user has not confirmed their email.'
    )

    # * attribute: enabled
    enabled: Optional[bool] = Field(
        default=None,
        description='Whether the user is enabled.'
    )

    # * attribute: kind
    kind: Optional[str] = Field(
        default=None,
        description='The user kind.'
    )

    # * attribute: status
    status: Optional[str] = Field(
        default=None,
        description='The user status (ACTIVE / INACTIVE / PENDING).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The user creation date (ISO8601).'
    )

    # * attribute: url
    url: Optional[str] = Field(
        default=None,
        description='The user profile URL.'
    )

    # * method: populate_legacy_photo_fields
    @model_validator(mode='before')
    @classmethod
    def populate_legacy_photo_fields(cls, data):
        '''
        Populate photo_original and photo_thumb from photo_url when those legacy fields are unset.
        '''

        # Only normalize mapping inputs.
        if not isinstance(data, dict):
            return data

        # Read the nested photo URL payload.
        photo_url = data.get('photo_url')
        if isinstance(photo_url, PhotoUrl):
            photo_url = photo_url.model_dump()
        if not isinstance(photo_url, dict):
            return data

        # Copy the payload so caller input is not mutated.
        data = dict(data)

        # Populate the legacy original photo URL.
        if data.get('photo_original') is None and photo_url.get('original') is not None:
            data['photo_original'] = photo_url.get('original')

        # Populate the legacy thumbnail photo URL.
        if data.get('photo_thumb') is None and photo_url.get('thumb') is not None:
            data['photo_thumb'] = photo_url.get('thumb')

        # Return the normalized payload.
        return data
