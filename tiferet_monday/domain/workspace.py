"""Tiferet Monday Workspace Domain Objects"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject
from .board import Board


# *** models

# ** model: workspace
class Workspace(MondayDomainObject):
    '''
    Represents a workspace in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the workspace.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the workspace.'
    )

    # * attribute: kind
    kind: Optional[str] = Field(
        default=None,
        description='The workspace kind (open / closed / template).'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='The workspace description.'
    )

    # * attribute: state
    state: Optional[str] = Field(
        default=None,
        description='The workspace state (active / archived / deleted).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The workspace creation date.'
    )

    # * attribute: is_default_workspace
    is_default_workspace: Optional[bool] = Field(
        default=None,
        description='Whether this is the default workspace of the product or account.'
    )


# ** model: folder
class Folder(MondayDomainObject):
    '''
    Represents a workspace folder in Monday.com.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the folder.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the folder.'
    )

    # * attribute: color
    color: Optional[str] = Field(
        default=None,
        description='The folder color (FolderColor).'
    )

    # * attribute: custom_icon
    custom_icon: Optional[str] = Field(
        default=None,
        description='The folder custom icon (FolderCustomIcon).'
    )

    # * attribute: font_weight
    font_weight: Optional[str] = Field(
        default=None,
        description='The folder font weight (FolderFontWeight).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The folder creation date.'
    )

    # * attribute: owner_id
    owner_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the folder owner.'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the workspace containing the folder, when supplied.'
    )

    # * attribute: parent_folder_id
    parent_folder_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the parent folder, when supplied.'
    )

    # * attribute: workspace
    workspace: Optional[Workspace] = Field(
        default=None,
        description='The workspace containing the folder.'
    )

    # * attribute: parent
    parent: Optional['Folder'] = Field(
        default=None,
        description='The parent folder.'
    )

    # * attribute: sub_folders
    sub_folders: List['Folder'] = Field(
        default_factory=list,
        description='The sub-folders inside this folder.'
    )

    # * attribute: children
    children: List[Board] = Field(
        default_factory=list,
        description='The boards inside this folder, not including sub-folders and dashboards.'
    )


# Rebuild the self-referencing folder model.
Folder.model_rebuild()
