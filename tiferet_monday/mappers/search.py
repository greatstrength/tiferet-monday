"""Tiferet Monday Search Mappers"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from .item import ItemMondayObject, UpdateMondayObject
from .board import BoardMondayObject
from .doc import DocumentMondayObject
from .user import UserMondayObject
from .workspace import WorkspaceMondayObject
from ..domain.search import (
    SearchIndexedItem,
    SearchIndexedBoard,
    SearchDocHighlights,
    SearchIndexedDoc,
    SearchIndexedUpdate,
    SearchIndexedUser,
    SearchIndexedWorkspace,
    SearchItemResult,
    SearchBoardResult,
    SearchDocResult,
    SearchUpdateResult,
    SearchUserResult,
    SearchWorkspaceResult,
    SearchItemResults,
    SearchBoardResults,
    SearchDocResults,
    SearchUpdateResults,
    SearchUserResults,
    SearchWorkspaceResults,
)

# *** mappers

# ** mapper: search_indexed_item_monday_object
class SearchIndexedItemMondayObject(SearchIndexedItem, MondayObject):
    '''
    MondayObject for search indexed item payloads.
    '''

    pass

# ** mapper: search_indexed_board_monday_object
class SearchIndexedBoardMondayObject(SearchIndexedBoard, MondayObject):
    '''
    MondayObject for search indexed board payloads.
    '''

    pass

# ** mapper: search_doc_highlights_monday_object
class SearchDocHighlightsMondayObject(SearchDocHighlights, MondayObject):
    '''
    MondayObject for search doc highlights payloads.
    '''

    pass

# ** mapper: search_indexed_doc_monday_object
class SearchIndexedDocMondayObject(SearchIndexedDoc, MondayObject):
    '''
    MondayObject for search indexed doc payloads.
    '''

    # * attribute: highlights
    highlights: Optional[SearchDocHighlightsMondayObject] = Field(
        default=None,
        description='Matched text snippets per searchable field. Null for non-lexical results.'
    )

# ** mapper: search_indexed_update_monday_object
class SearchIndexedUpdateMondayObject(SearchIndexedUpdate, MondayObject):
    '''
    MondayObject for search indexed update payloads.
    '''

    pass

# ** mapper: search_indexed_user_monday_object
class SearchIndexedUserMondayObject(SearchIndexedUser, MondayObject):
    '''
    MondayObject for search indexed user payloads.
    '''

    pass

# ** mapper: search_indexed_workspace_monday_object
class SearchIndexedWorkspaceMondayObject(SearchIndexedWorkspace, MondayObject):
    '''
    MondayObject for search indexed workspace payloads.
    '''

    pass

# ** mapper: search_item_result_monday_object
class SearchItemResultMondayObject(SearchItemResult, MondayObject):
    '''
    MondayObject for search item result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedItemMondayObject = Field(
        ...,
        description='The item data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[ItemMondayObject] = Field(
        default=None,
        description='The live item data. Null when the item cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_board_result_monday_object
class SearchBoardResultMondayObject(SearchBoardResult, MondayObject):
    '''
    MondayObject for search board result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedBoardMondayObject = Field(
        ...,
        description='The board data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[BoardMondayObject] = Field(
        default=None,
        description='The live board data. Null when the board cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_doc_result_monday_object
class SearchDocResultMondayObject(SearchDocResult, MondayObject):
    '''
    MondayObject for search doc result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedDocMondayObject = Field(
        ...,
        description='The doc data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[DocumentMondayObject] = Field(
        default=None,
        description='The live doc data. Null when the doc cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_update_result_monday_object
class SearchUpdateResultMondayObject(SearchUpdateResult, MondayObject):
    '''
    MondayObject for search update result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedUpdateMondayObject = Field(
        ...,
        description='The update data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[UpdateMondayObject] = Field(
        default=None,
        description='The live update data. Null when the update cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_user_result_monday_object
class SearchUserResultMondayObject(SearchUserResult, MondayObject):
    '''
    MondayObject for search user result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedUserMondayObject = Field(
        ...,
        description='The user data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[UserMondayObject] = Field(
        default=None,
        description='The live user data. Null when the user cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_workspace_result_monday_object
class SearchWorkspaceResultMondayObject(SearchWorkspaceResult, MondayObject):
    '''
    MondayObject for search workspace result payloads.
    '''

    # * attribute: indexed_data
    indexed_data: SearchIndexedWorkspaceMondayObject = Field(
        ...,
        description='The workspace data from the search index.'
    )

    # * attribute: live_data
    live_data: Optional[WorkspaceMondayObject] = Field(
        default=None,
        description='The live workspace data. Null when the workspace cannot be resolved (deleted, inaccessible, or indexing lag).'
    )

# ** mapper: search_item_results_monday_object
class SearchItemResultsMondayObject(SearchItemResults, MondayObject):
    '''
    MondayObject for search item results payloads.
    '''

    # * attribute: results
    results: List[SearchItemResultMondayObject] = Field(
        default_factory=list,
        description='The list of item search results.'
    )

# ** mapper: search_board_results_monday_object
class SearchBoardResultsMondayObject(SearchBoardResults, MondayObject):
    '''
    MondayObject for search board results payloads.
    '''

    # * attribute: results
    results: List[SearchBoardResultMondayObject] = Field(
        default_factory=list,
        description='The list of board search results.'
    )

# ** mapper: search_doc_results_monday_object
class SearchDocResultsMondayObject(SearchDocResults, MondayObject):
    '''
    MondayObject for search doc results payloads.
    '''

    # * attribute: results
    results: List[SearchDocResultMondayObject] = Field(
        default_factory=list,
        description='The list of doc search results.'
    )

# ** mapper: search_update_results_monday_object
class SearchUpdateResultsMondayObject(SearchUpdateResults, MondayObject):
    '''
    MondayObject for search update results payloads.
    '''

    # * attribute: results
    results: List[SearchUpdateResultMondayObject] = Field(
        default_factory=list,
        description='The list of update search results.'
    )

# ** mapper: search_user_results_monday_object
class SearchUserResultsMondayObject(SearchUserResults, MondayObject):
    '''
    MondayObject for search user results payloads.
    '''

    # * attribute: results
    results: List[SearchUserResultMondayObject] = Field(
        default_factory=list,
        description='The list of user search results.'
    )

# ** mapper: search_workspace_results_monday_object
class SearchWorkspaceResultsMondayObject(SearchWorkspaceResults, MondayObject):
    '''
    MondayObject for search workspace results payloads.
    '''

    # * attribute: results
    results: List[SearchWorkspaceResultMondayObject] = Field(
        default_factory=list,
        description='The list of workspace search results.'
    )
