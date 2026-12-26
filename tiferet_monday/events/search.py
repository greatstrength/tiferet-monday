"""Tiferet Monday Search Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..interfaces.search import SearchService
from ..domain.search import (
    SearchItemResults,
    SearchBoardResults,
    SearchDocResults,
    SearchUpdateResults,
    SearchUserResults,
    SearchWorkspaceResults,
)
from ..mappers.search import (
    SearchBoardResultsMondayObject,
    SearchDocResultsMondayObject,
    SearchItemResultsMondayObject,
    SearchUpdateResultsMondayObject,
    SearchUserResultsMondayObject,
    SearchWorkspaceResultsMondayObject,
)


# *** events

# ** event: search_items
class SearchItems(MondayEvent):
    '''
    Event to search items via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchItems event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None,
                **kwargs) -> SearchItemResults:
        '''
        Search items via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The SearchItemResults domain object.
        :rtype: SearchItemResults
        '''

        # Search via the service.
        data = self.search_service.search_items(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
        )

        # Return the search results domain object.
        return SearchItemResultsMondayObject.model_validate(data or {}).map()

# ** event: search_boards
class SearchBoards(MondayEvent):
    '''
    Event to search boards via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchBoards event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None,
                **kwargs) -> SearchBoardResults:
        '''
        Search boards via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The SearchBoardResults domain object.
        :rtype: SearchBoardResults
        '''

        # Search via the service.
        data = self.search_service.search_boards(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
        )

        # Return the search results domain object.
        return SearchBoardResultsMondayObject.model_validate(data or {}).map()

# ** event: search_docs
class SearchDocs(MondayEvent):
    '''
    Event to search docs via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchDocs event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None, workspace_ids: Optional[List[str]] = None, ids: Optional[List[str]] = None,
                **kwargs) -> SearchDocResults:
        '''
        Search docs via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param ids: Optional ids filter.
        :type ids: Optional[List[str]]
        :return: The SearchDocResults domain object.
        :rtype: SearchDocResults
        '''

        # Search via the service.
        data = self.search_service.search_docs(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            workspace_ids=workspace_ids,
            ids=ids,
        )

        # Return the search results domain object.
        return SearchDocResultsMondayObject.model_validate(data or {}).map()

# ** event: search_updates
class SearchUpdates(MondayEvent):
    '''
    Event to search updates via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchUpdates event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None, board_ids: Optional[List[str]] = None, workspace_ids: Optional[List[str]] = None, creator_ids: Optional[List[str]] = None,
                **kwargs) -> SearchUpdateResults:
        '''
        Search updates via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param creator_ids: Optional creator ids filter.
        :type creator_ids: Optional[List[str]]
        :return: The SearchUpdateResults domain object.
        :rtype: SearchUpdateResults
        '''

        # Search via the service.
        data = self.search_service.search_updates(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            board_ids=board_ids,
            workspace_ids=workspace_ids,
            creator_ids=creator_ids,
        )

        # Return the search results domain object.
        return SearchUpdateResultsMondayObject.model_validate(data or {}).map()

# ** event: search_users
class SearchUsers(MondayEvent):
    '''
    Event to search users via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchUsers event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                **kwargs) -> SearchUserResults:
        '''
        Search users via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :return: The SearchUserResults domain object.
        :rtype: SearchUserResults
        '''

        # Search via the service.
        data = self.search_service.search_users(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
        )

        # Return the search results domain object.
        return SearchUserResultsMondayObject.model_validate(data or {}).map()

# ** event: search_workspaces
class SearchWorkspaces(MondayEvent):
    '''
    Event to search workspaces via the Monday.com search namespace.
    '''

    # * attribute: search_service
    search_service: SearchService

    # * init
    def __init__(self, search_service: SearchService):
        '''
        Initialize the SearchWorkspaces event.

        :param search_service: The search service.
        :type search_service: SearchService
        '''

        # Set the search service dependency.
        self.search_service = search_service

    # * method: execute
    def execute(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None, workspace_ids: Optional[List[str]] = None, kind: Optional[str] = None,
                **kwargs) -> SearchWorkspaceResults:
        '''
        Search workspaces via the Monday.com search namespace.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param kind: Optional kind filter.
        :type kind: Optional[str]
        :return: The SearchWorkspaceResults domain object.
        :rtype: SearchWorkspaceResults
        '''

        # Search via the service.
        data = self.search_service.search_workspaces(
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            workspace_ids=workspace_ids,
            kind=kind,
        )

        # Return the search results domain object.
        return SearchWorkspaceResultsMondayObject.model_validate(data or {}).map()
