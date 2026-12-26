"""Tiferet Monday Search Domain Objects"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject
from .board import Board
from .doc import Document
from .item import Item, Update
from .user import User
from .workspace import Workspace


# *** models

# ** model: search_indexed_item
class SearchIndexedItem(MondayDomainObject):
    '''
    Represents item data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The item ID.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The item name.'
    )

    # * attribute: url
    url: str = Field(
        ...,
        description='The URL to view this item.'
    )

    # * attribute: board_id
    board_id: Optional[str] = Field(
        default=None,
        description='The ID of the board containing this item.'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The ID of the workspace containing this item.'
    )


# ** model: search_indexed_board
class SearchIndexedBoard(MondayDomainObject):
    '''
    Represents board data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The board ID.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The board name.'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='The board description.'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The ID of the workspace containing this board.'
    )

    # * attribute: creator_id
    creator_id: Optional[str] = Field(
        default=None,
        description='The ID of the user who created this board.'
    )

    # * attribute: url
    url: str = Field(
        ...,
        description='The URL to view this board.'
    )


# ** model: search_doc_highlights
class SearchDocHighlights(MondayDomainObject):
    '''
    Represents matched text snippets per searchable document field.
    '''

    # * attribute: name
    name: Optional[List[str]] = Field(
        default=None,
        description='Highlighted fragments from the document name with <em> tags around matched terms.'
    )

    # * attribute: content
    content: Optional[List[str]] = Field(
        default=None,
        description='Highlighted fragments from the document content with <em> tags around matched terms.'
    )


# ** model: search_indexed_doc
class SearchIndexedDoc(MondayDomainObject):
    '''
    Represents document data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The document ID.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The document name.'
    )

    # * attribute: workspace_id
    workspace_id: Optional[str] = Field(
        default=None,
        description='The ID of the workspace containing this document.'
    )

    # * attribute: highlights
    highlights: Optional[SearchDocHighlights] = Field(
        default=None,
        description='Matched text snippets per searchable field. Null for non-lexical results.'
    )


# ** model: search_indexed_update
class SearchIndexedUpdate(MondayDomainObject):
    '''
    Represents update data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The update ID.'
    )

    # * attribute: body
    body: str = Field(
        ...,
        description='The update content (HTML formatted).'
    )

    # * attribute: creator_id
    creator_id: str = Field(
        ...,
        description='The ID of the user who created the update.'
    )

    # * attribute: item_id
    item_id: str = Field(
        ...,
        description='The ID of the item this update belongs to.'
    )

    # * attribute: board_id
    board_id: str = Field(
        ...,
        description='The ID of the board containing this update.'
    )

    # * attribute: created_at
    created_at: str = Field(
        ...,
        description='The ISO timestamp when the update was created.'
    )

    # * attribute: updated_at
    updated_at: str = Field(
        ...,
        description='The ISO timestamp when the update was last modified.'
    )


# ** model: search_indexed_user
class SearchIndexedUser(MondayDomainObject):
    '''
    Represents user data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The user ID.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description="The user's full name."
    )

    # * attribute: email
    email: str = Field(
        ...,
        description="The user's email address."
    )


# ** model: search_indexed_workspace
class SearchIndexedWorkspace(MondayDomainObject):
    '''
    Represents workspace data stored in the Monday.com search index.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The workspace ID.'
    )

    # * attribute: name
    name: str = Field(
        ...,
        description='The workspace name.'
    )

    # * attribute: kind
    kind: str = Field(
        ...,
        description='The workspace kind (open or closed).'
    )

    # * attribute: description
    description: Optional[str] = Field(
        default=None,
        description='The workspace description.'
    )

    # * attribute: state
    state: str = Field(
        ...,
        description='The workspace state (active, archived, or deleted).'
    )


# ** model: search_item_result
class SearchItemResult(MondayDomainObject):
    '''
    Represents a single item search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the item.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedItem = Field(
        ...,
        description='The item data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[Item] = Field(
        default=None,
        description='The live item data. Null when the item cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_board_result
class SearchBoardResult(MondayDomainObject):
    '''
    Represents a single board search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the board.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedBoard = Field(
        ...,
        description='The board data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[Board] = Field(
        default=None,
        description='The live board data. Null when the board cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_doc_result
class SearchDocResult(MondayDomainObject):
    '''
    Represents a single doc search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the doc.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedDoc = Field(
        ...,
        description='The doc data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[Document] = Field(
        default=None,
        description='The live doc data. Null when the doc cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_update_result
class SearchUpdateResult(MondayDomainObject):
    '''
    Represents a single update search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the update.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedUpdate = Field(
        ...,
        description='The update data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[Update] = Field(
        default=None,
        description='The live update data. Null when the update cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_user_result
class SearchUserResult(MondayDomainObject):
    '''
    Represents a single user search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the user.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedUser = Field(
        ...,
        description='The user data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[User] = Field(
        default=None,
        description='The live user data. Null when the user cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_workspace_result
class SearchWorkspaceResult(MondayDomainObject):
    '''
    Represents a single workspace search result with indexed and live data.
    '''

    # * attribute: id
    id: str = Field(
        ...,
        description='The unique identifier of the workspace.'
    )

    # * attribute: indexed_data
    indexed_data: SearchIndexedWorkspace = Field(
        ...,
        description='The workspace data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[Workspace] = Field(
        default=None,
        description='The live workspace data. Null when the workspace cannot be resolved (deleted, inaccessible, or indexing lag).'
    )


# ** model: search_item_results
class SearchItemResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of item search results.
    '''

    # * attribute: results
    results: List[SearchItemResult] = Field(
        default_factory=list,
        description='The list of item search results.'
    )


# ** model: search_board_results
class SearchBoardResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of board search results.
    '''

    # * attribute: results
    results: List[SearchBoardResult] = Field(
        default_factory=list,
        description='The list of board search results.'
    )


# ** model: search_doc_results
class SearchDocResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of doc search results.
    '''

    # * attribute: results
    results: List[SearchDocResult] = Field(
        default_factory=list,
        description='The list of doc search results.'
    )


# ** model: search_update_results
class SearchUpdateResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of update search results.
    '''

    # * attribute: results
    results: List[SearchUpdateResult] = Field(
        default_factory=list,
        description='The list of update search results.'
    )


# ** model: search_user_results
class SearchUserResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of user search results.
    '''

    # * attribute: results
    results: List[SearchUserResult] = Field(
        default_factory=list,
        description='The list of user search results.'
    )


# ** model: search_workspace_results
class SearchWorkspaceResults(MondayDomainObject):
    '''
    Represents the wrapper for a list of workspace search results.
    '''

    # * attribute: results
    results: List[SearchWorkspaceResult] = Field(
        default_factory=list,
        description='The list of workspace search results.'
    )
