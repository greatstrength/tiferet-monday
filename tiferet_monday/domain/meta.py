"""Tiferet Monday Meta Domain Objects"""

# *** imports

# ** core
from typing import Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject


# *** models

# ** model: complexity
class Complexity(MondayDomainObject):
    '''
    Represents the Monday.com API complexity budget for a request.
    '''

    # * attribute: before
    before: Optional[int] = Field(
        default=None,
        description='The complexity budget available before the request.'
    )

    # * attribute: after
    after: Optional[int] = Field(
        default=None,
        description='The complexity budget remaining after the request.'
    )

    # * attribute: query
    query: Optional[int] = Field(
        default=None,
        description='The complexity cost of the request.'
    )

    # * attribute: reset_in_x_seconds
    reset_in_x_seconds: Optional[int] = Field(
        default=None,
        description='The number of seconds until the complexity budget resets.'
    )


# ** model: api_version
class ApiVersion(MondayDomainObject):
    '''
    Represents a Monday.com API version.
    '''

    # * attribute: value
    value: Optional[str] = Field(
        default=None,
        description='The API version value (e.g. 2026-10).'
    )

    # * attribute: display_name
    display_name: Optional[str] = Field(
        default=None,
        description='The display name of the API version.'
    )

    # * attribute: kind
    kind: Optional[str] = Field(
        default=None,
        description='The API version kind (current / deprecated / dev / maintenance / old__maintenance / old_previous_maintenance / previous_maintenance / release_candidate).'
    )
