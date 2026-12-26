"""Tiferet Monday Search Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: search_service
class SearchService(MondayService):
    '''
    Service interface for Monday.com cross-entity search operations.
    '''

    # * method: search_items
    @abstractmethod
    def search_items(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                board_ids: Optional[List[str]] = None,
                workspace_ids: Optional[List[str]] = None) -> dict:
        '''
        Search items in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board IDs to restrict the search to.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace IDs to restrict the search to.
        :type workspace_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: search_boards
    @abstractmethod
    def search_boards(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                board_ids: Optional[List[str]] = None,
                workspace_ids: Optional[List[str]] = None) -> dict:
        '''
        Search boards in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board IDs to restrict the search to.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace IDs to restrict the search to.
        :type workspace_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: search_docs
    @abstractmethod
    def search_docs(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                workspace_ids: Optional[List[str]] = None,
                ids: Optional[List[str]] = None) -> dict:
        '''
        Search docs in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace IDs to restrict the search to.
        :type workspace_ids: Optional[List[str]]
        :param ids: Optional doc IDs to restrict the search to.
        :type ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: search_updates
    @abstractmethod
    def search_updates(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                board_ids: Optional[List[str]] = None,
                workspace_ids: Optional[List[str]] = None,
                creator_ids: Optional[List[str]] = None) -> dict:
        '''
        Search updates in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param board_ids: Optional board IDs to restrict the search to.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace IDs to restrict the search to.
        :type workspace_ids: Optional[List[str]]
        :param creator_ids: Optional creator user IDs to restrict the search to.
        :type creator_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: search_users
    @abstractmethod
    def search_users(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,) -> dict:
        '''
        Search users in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: search_workspaces
    @abstractmethod
    def search_workspaces(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                workspace_ids: Optional[List[str]] = None,
                kind: Optional[str] = None) -> dict:
        '''
        Search workspaces in the Monday.com search index.

        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional creation and last-update time window (CrossEntityDateRangeInput).
        :type date_range: Optional[Dict[str, Any]]
        :param workspace_ids: Optional workspace IDs to restrict the search to.
        :type workspace_ids: Optional[List[str]]
        :param kind: Optional workspace kind filter.
        :type kind: Optional[str]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''
        raise NotImplementedError()
