"""Tiferet Monday Asset Domain Objects"""

# *** imports

# ** core
from typing import Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject
from .user import User


# *** models

# ** model: asset
class Asset(MondayDomainObject):
    '''
    Represents a file asset stored in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the asset.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The file name of the asset.'
    )

    # * attribute: url
    url: Optional[str] = Field(
        default=None,
        description='The URL of the asset.'
    )

    # * attribute: public_url
    public_url: Optional[str] = Field(
        default=None,
        description='The public URL of the asset, valid for one hour.'
    )

    # * attribute: url_thumbnail
    url_thumbnail: Optional[str] = Field(
        default=None,
        description='The thumbnail URL of the asset, when the asset is an image.'
    )

    # * attribute: file_extension
    file_extension: Optional[str] = Field(
        default=None,
        description='The file extension of the asset.'
    )

    # * attribute: file_size
    file_size: Optional[int] = Field(
        default=None,
        description='The size of the asset in bytes.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the asset (ISO8601).'
    )

    # * attribute: original_geometry
    original_geometry: Optional[str] = Field(
        default=None,
        description='The original geometry (dimensions) of the asset, when the asset is an image.'
    )

    # * attribute: uploaded_by
    uploaded_by: Optional[User] = Field(
        default=None,
        description='The user who uploaded the asset.'
    )
