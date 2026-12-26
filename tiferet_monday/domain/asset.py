"""Tiferet Monday Asset Domain Objects"""

# *** imports

# ** core
from typing import Optional

# ** infra
from pydantic import AliasChoices, Field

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


# ** model: file_input
class FileInput(MondayDomainObject):
    '''
    Represents a file entry for the update_assets_on_item mutation.
    Links an existing asset, an external file URL, or a Monday doc to a file column.
    '''

    # * attribute: name
    name: str = Field(
        ...,
        description='The display name of the file entry.'
    )

    # * attribute: file_type
    file_type: str = Field(
        ...,
        validation_alias=AliasChoices('file_type', 'fileType'),
        serialization_alias='fileType',
        description='The file column value type (asset / box / doc / dropbox / google_drive / link / onedrive).'
    )

    # * attribute: asset_id
    asset_id: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices('asset_id', 'assetId'),
        serialization_alias='assetId',
        description='The ID of an existing asset, when file_type is asset.'
    )

    # * attribute: link_to_file
    link_to_file: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices('link_to_file', 'linkToFile'),
        serialization_alias='linkToFile',
        description='The external file URL, when file_type is an external source or link.'
    )

    # * attribute: object_id
    object_id: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices('object_id', 'objectId'),
        serialization_alias='objectId',
        description='The Monday doc object ID, when file_type is doc.'
    )

    # * method: to_api
    def to_api(self) -> dict:
        '''
        Serialize the file entry to the Monday.com FileInput shape.

        :return: The FileInput dict using Monday.com field names.
        :rtype: dict
        '''

        # Dump by serialization alias, dropping unset optional fields.
        return self.model_dump(by_alias=True, exclude_none=True)
