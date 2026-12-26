"""Tiferet Monday Search Repos"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.search import SearchService


# *** constants

# ** constant: search_id_filters
SEARCH_ID_FILTERS = ('board_ids', 'workspace_ids', 'ids', 'creator_ids')


# *** repos

# ** repo: search_v2_repository
class SearchV2Repository(SearchService, MondayApiV2Repository):
    '''
    Concrete SearchService implementation using the Monday.com GraphQL API search namespace.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the search repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: _search (helper)
    def _search(self,
                field: str,
                selection: str,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None,
                filters: Optional[Dict[str, Any]] = None,
                filter_types: Optional[Dict[str, str]] = None) -> dict:
        '''
        Execute a search namespace query for a single entity field.
        Optional arguments are included only when set.

        :param field: The search namespace field (items / boards / docs / updates / users / workspaces).
        :type field: str
        :param selection: The result selection set.
        :type selection: str
        :param query: The search query string.
        :type query: str
        :param limit: Optional maximum number of results.
        :type limit: Optional[int]
        :param strategy: Optional search strategy (SPEED / BALANCED / QUALITY).
        :type strategy: Optional[str]
        :param date_range: Optional CrossEntityDateRangeInput dict.
        :type date_range: Optional[Dict[str, Any]]
        :param filters: Optional entity-specific filter values keyed by argument name.
        :type filters: Optional[Dict[str, Any]]
        :param filter_types: GraphQL types keyed by filter argument name.
        :type filter_types: Optional[Dict[str, str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Build variables and dynamic params.
        variables: Dict[str, Any] = {'query': query}
        params = ['$query: String!']
        args = ['query: $query']

        # Include optional common arguments only when set.
        if limit is not None:
            variables['limit'] = limit
            params.append('$limit: Int')
            args.append('limit: $limit')

        if strategy is not None:
            variables['strategy'] = strategy
            params.append('$strategy: SearchStrategy')
            args.append('strategy: $strategy')

        if date_range is not None:
            variables['dateRange'] = date_range
            params.append('$dateRange: CrossEntityDateRangeInput')
            args.append('date_range: $dateRange')

        # Include optional entity-specific filters only when set.
        for name, value in (filters or {}).items():
            if value is None:
                continue
            var = ''.join(part.capitalize() if i else part for i, part in enumerate(name.split('_')))
            if name in SEARCH_ID_FILTERS:
                value = [str(v) for v in value]
            variables[var] = value
            params.append(f'${var}: {(filter_types or {})[name]}')
            args.append(f'{name}: ${var}')

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ({', '.join(params)}) {{
                    search {{
                        {field} ({', '.join(args)}) {{
                            results {{
                                {selection}
                            }}
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: self._normalize(field, ((data.get('search') or {}).get(field)) or {}),
        )

    # * method: _normalize (static)
    @staticmethod
    def _normalize(field: str, wrapper: dict) -> dict:
        '''
        Normalize a search results wrapper, dropping null results and flattening
        nested item board/group structures in live item data.

        :param field: The search namespace field.
        :type field: str
        :param wrapper: The raw results wrapper.
        :type wrapper: dict
        :return: The normalized results wrapper.
        :rtype: dict
        '''

        # Collect non-null results.
        results = [dict(r) for r in (wrapper.get('results') or []) if r]

        # Flatten nested board/group structures on live item data.
        if field == 'items':
            for result in results:
                live = result.get('live_data')
                if isinstance(live, dict):
                    live = dict(live)
                    if isinstance(live.get('board'), dict):
                        live['board_id'] = str(live.pop('board').get('id', ''))
                    if isinstance(live.get('group'), dict):
                        live['group_id'] = str(live.pop('group').get('id', ''))
                    result['live_data'] = live

        # Return the normalized wrapper.
        return {'results': results}

    # * method: search_items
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
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Execute the search query.
        return self._search(
            field='items',
            selection="""id
                        indexed_data {
                            id
                            name
                            url
                            board_id
                            workspace_id
                        }
                        live_data {
                            id
                            name
                            board { id }
                            group { id }
                            state
                            created_at
                            updated_at
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters={'board_ids': board_ids, 'workspace_ids': workspace_ids},
            filter_types={'board_ids': '[ID!]', 'workspace_ids': '[ID!]'},
        )

    # * method: search_boards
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
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Execute the search query.
        return self._search(
            field='boards',
            selection="""id
                        indexed_data {
                            id
                            name
                            description
                            workspace_id
                            creator_id
                            url
                        }
                        live_data {
                            id
                            name
                            description
                            board_kind
                            state
                            workspace_id
                            permissions
                            updated_at
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters={'board_ids': board_ids, 'workspace_ids': workspace_ids},
            filter_types={'board_ids': '[ID!]', 'workspace_ids': '[ID!]'},
        )

    # * method: search_docs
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
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param ids: Optional ids filter.
        :type ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Execute the search query.
        return self._search(
            field='docs',
            selection="""id
                        indexed_data {
                            id
                            name
                            workspace_id
                            highlights {
                                name
                                content
                            }
                        }
                        live_data {
                            id
                            object_id
                            name
                            doc_kind
                            workspace_id
                            doc_folder_id
                            url
                            relative_url
                            created_at
                            updated_at
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters={'workspace_ids': workspace_ids, 'ids': ids},
            filter_types={'workspace_ids': '[ID!]', 'ids': '[ID!]'},
        )

    # * method: search_updates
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
        :param board_ids: Optional board ids filter.
        :type board_ids: Optional[List[str]]
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param creator_ids: Optional creator ids filter.
        :type creator_ids: Optional[List[str]]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Execute the search query.
        return self._search(
            field='updates',
            selection="""id
                        indexed_data {
                            id
                            body
                            creator_id
                            item_id
                            board_id
                            created_at
                            updated_at
                        }
                        live_data {
                            id
                            body
                            text_body
                            creator_id
                            item_id
                            created_at
                            updated_at
                            edited_at
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters={'board_ids': board_ids, 'workspace_ids': workspace_ids, 'creator_ids': creator_ids},
            filter_types={'board_ids': '[ID!]', 'workspace_ids': '[ID!]', 'creator_ids': '[ID!]'},
        )

    # * method: search_users
    def search_users(self,
                query: str,
                limit: Optional[int] = None,
                strategy: Optional[str] = None,
                date_range: Optional[Dict[str, Any]] = None) -> dict:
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

        # Execute the search query.
        return self._search(
            field='users',
            selection="""id
                        indexed_data {
                            id
                            name
                            email
                        }
                        live_data {
                            id
                            name
                            email
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters=None,
            filter_types=None,
        )

    # * method: search_workspaces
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
        :param workspace_ids: Optional workspace ids filter.
        :type workspace_ids: Optional[List[str]]
        :param kind: Optional kind filter.
        :type kind: Optional[str]
        :return: The search results wrapper data dict (results).
        :rtype: dict
        '''

        # Execute the search query.
        return self._search(
            field='workspaces',
            selection="""id
                        indexed_data {
                            id
                            name
                            kind
                            description
                            state
                        }
                        live_data {
                            id
                            name
                            kind
                            description
                            state
                            created_at
                            is_default_workspace
                        }""",
            query=query,
            limit=limit,
            strategy=strategy,
            date_range=date_range,
            filters={'workspace_ids': workspace_ids, 'kind': kind},
            filter_types={'workspace_ids': '[ID!]', 'kind': 'String'},
        )
