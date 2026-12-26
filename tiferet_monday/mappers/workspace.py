"""Tiferet Monday Workspace Mappers"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from .board import BoardMondayObject
from ..domain.workspace import Workspace, Folder

# *** mappers

# ** mapper: workspace_monday_object
class WorkspaceMondayObject(Workspace, MondayObject):
    '''
    MondayObject for workspace payloads.
    '''

    pass

# ** mapper: folder_monday_object
class FolderMondayObject(Folder, MondayObject):
    '''
    MondayObject for folder payloads.
    '''

    # * attribute: workspace
    workspace: Optional[WorkspaceMondayObject] = Field(
        default=None,
        description='The workspace containing the folder.'
    )

    # * attribute: parent
    parent: Optional['FolderMondayObject'] = Field(
        default=None,
        description='The parent folder.'
    )

    # * attribute: sub_folders
    sub_folders: List['FolderMondayObject'] = Field(
        default_factory=list,
        description='The sub-folders inside this folder.'
    )

    # * attribute: children
    children: List[BoardMondayObject] = Field(
        default_factory=list,
        description='The boards inside this folder, not including sub-folders and dashboards.'
    )

# Rebuild the self-referencing folder mapper.
FolderMondayObject.model_rebuild()
