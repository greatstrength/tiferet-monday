"""Tiferet Monday Doc Domain Objects"""

# *** imports

# ** core
from typing import Any, List, Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject
from .user import User
from .workspace import Workspace


# *** models

# ** model: document_block
class DocumentBlock(MondayDomainObject):
    '''
    Represents a content block in a Monday.com doc.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the block.'
    )

    # * attribute: doc_id
    doc_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the document containing the block.'
    )

    # * attribute: parent_block_id
    parent_block_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the parent block, for nested blocks.'
    )

    # * attribute: type
    type: Optional[str] = Field(
        default=None,
        description='The block content type.'
    )

    # * attribute: content
    content: Optional[Any] = Field(
        default=None,
        description='The block content (JSON).'
    )

    # * attribute: position
    position: Optional[float] = Field(
        default=None,
        description='The position of the block in the document.'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the block.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last updated date of the block.'
    )

    # * attribute: created_by
    created_by: Optional[User] = Field(
        default=None,
        description='The user who created the block.'
    )


# ** model: document
class Document(MondayDomainObject):
    '''
    Represents a Monday.com doc.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique document ID used in every API call that references the doc.'
    )

    # * attribute: object_id
    object_id: Optional[str] = Field(
        default=None,
        description='The identifier that appears in the doc URL. Do not use it where a document ID is expected.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The name of the document.'
    )

    # * attribute: doc_kind
    doc_kind: Optional[str] = Field(
        default=None,
        description='The kind of the document (public / private / share).'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the workspace containing the document.'
    )

    # * attribute: doc_folder_id
    doc_folder_id: Optional[str] = Field(
        default=None,
        description='The unique identifier of the folder containing the document.'
    )

    # * attribute: url
    url: Optional[str] = Field(
        default=None,
        description='The direct URL of the document.'
    )

    # * attribute: relative_url
    relative_url: Optional[str] = Field(
        default=None,
        description='The relative URL of the document.'
    )

    # * attribute: settings
    settings: Optional[Any] = Field(
        default=None,
        description='The document settings (JSON).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='The creation date of the document.'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='The last updated date of the document.'
    )

    # * attribute: created_by
    created_by: Optional[User] = Field(
        default=None,
        description='The user who created the document.'
    )

    # * attribute: workspace
    workspace: Optional[Workspace] = Field(
        default=None,
        description='The workspace containing the document.'
    )

    # * attribute: blocks
    blocks: Optional[List[DocumentBlock]] = Field(
        default=None,
        description='The content blocks of the document, when requested.'
    )
