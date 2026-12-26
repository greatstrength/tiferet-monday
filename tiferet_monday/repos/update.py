"""Tiferet Monday Update Repos"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.update import UpdateService


# *** repos

# ** repo: update_v2_repository
class UpdateV2Repository(UpdateService, MondayApiV2Repository):
    '''
    Concrete UpdateService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the update repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * constant: update_fields
    UPDATE_FIELDS = """
                        id
                        body
                        text_body
                        creator_id
                        item_id
                        created_at
                        updated_at
                        edited_at
                        pinned_to_top {
                            item_id
                        }
                        likes {
                            id
                            creator_id
                            reaction_type
                            created_at
                            updated_at
                        }
                        replies {
                            id
                            creator_id
                            body
                        }
    """

    # * method: query_updates
    def query_updates(self,
                      item_id: str = None,
                      limit: int = 25,
                      page: int = 1,
                      ids: Optional[List[str]] = None,
                      from_date: Optional[str] = None,
                      to_date: Optional[str] = None) -> List[dict]:
        '''
        Query updates from the Monday.com API.

        :param item_id: Optional item ID to filter updates.
        :type item_id: str
        :param limit: Number of updates to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param ids: Optional update IDs to filter.
        :type ids: Optional[List[str]]
        :param from_date: Optional inclusive start date (ISO 8601). Applied to the global updates query only, since Item.updates does not accept date filters.
        :type from_date: Optional[str]
        :param to_date: Optional inclusive end date (ISO 8601). Applied to the global updates query only, since Item.updates does not accept date filters.
        :type to_date: Optional[str]
        :return: List of update data dicts.
        :rtype: List[dict]
        '''

        # If item_id is provided, query updates via items.
        if item_id:
            variables = {
                'itemId': int(item_id),
                'limit': limit,
            }
            decls = []
            args = []
            if ids is not None:
                variables['ids'] = [int(update_id) for update_id in ids]
                decls.append('$ids: [ID!]')
                args.append('ids: $ids')
            decl = (', ' + ', '.join(decls)) if decls else ''
            arg = (', ' + ', '.join(args)) if args else ''
            query = (
                'query ($itemId: ID!, $limit: Int!' + decl + ') {'
                ' items (ids: [$itemId]) {'
                ' updates (limit: $limit' + arg + ') {'
                + self.UPDATE_FIELDS +
                ' } } }'
            )
            return self.execute_query(
                query=query,
                variables=variables,
                start_node=lambda data: (data.get('items') or [{}])[0].get('updates', []) if data.get('items') else [],
            )

        # Otherwise, query updates globally.
        variables = {
            'limit': limit,
            'page': page,
        }
        decls = []
        args = []
        if ids is not None:
            variables['ids'] = [int(update_id) for update_id in ids]
            decls.append('$ids: [ID!]')
            args.append('ids: $ids')
        if from_date is not None:
            variables['fromDate'] = from_date
            decls.append('$fromDate: String')
            args.append('from_date: $fromDate')
        if to_date is not None:
            variables['toDate'] = to_date
            decls.append('$toDate: String')
            args.append('to_date: $toDate')
        decl = (', ' + ', '.join(decls)) if decls else ''
        arg = (', ' + ', '.join(args)) if args else ''
        query = (
            'query ($limit: Int!, $page: Int!' + decl + ') {'
            ' updates (limit: $limit, page: $page' + arg + ') {'
            + self.UPDATE_FIELDS +
            ' } }'
        )
        return self.execute_query(
            query=query,
            variables=variables,
            start_node=lambda data: data.get('updates') or [],
        )

    # * method: create_update
    def create_update(self,
                      item_id: str,
                      body: str,
                      parent_id: str = None,
                      mentions_list: Optional[List[Dict[str, Any]]] = None,
                      original_creation_date: Optional[str] = None,
                      use_app_info: Optional[bool] = None) -> dict:
        '''
        Create an update (comment) on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body text.
        :type body: str
        :param parent_id: Optional parent update ID (for replies).
        :type parent_id: str
        :param mentions_list: Optional mentions, each with id and type (User, Team, Project, Board, Agent).
        :type mentions_list: Optional[List[Dict[str, Any]]]
        :param original_creation_date: Optional original creation date of the update.
        :type original_creation_date: Optional[str]
        :param use_app_info: Optional flag to use app info for the post creator.
        :type use_app_info: Optional[bool]
        :return: The created update data.
        :rtype: dict
        '''

        # Build variables.
        variables = {
            'itemId': int(item_id),
            'body': body,
        }

        # Build dynamic params for optional arguments.
        params = '$itemId: ID!, $body: String!'
        args = 'item_id: $itemId, body: $body'
        if parent_id:
            variables['parentId'] = int(parent_id)
            params += ', $parentId: ID'
            args += ', parent_id: $parentId'
        if mentions_list is not None:
            variables['mentionsList'] = mentions_list
            params += ', $mentionsList: [UpdateMention]'
            args += ', mentions_list: $mentionsList'
        if original_creation_date is not None:
            variables['originalCreationDate'] = original_creation_date
            params += ', $originalCreationDate: String'
            args += ', original_creation_date: $originalCreationDate'
        if use_app_info is not None:
            variables['useAppInfo'] = use_app_info
            params += ', $useAppInfo: Boolean'
            args += ', use_app_info: $useAppInfo'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ({params}) {{
                    create_update ({args}) {{
                        id
                        body
                        text_body
                        creator_id
                        item_id
                        created_at
                        updated_at
                        edited_at
                        pinned_to_top {{
                            item_id
                        }}
                        likes {{
                            id
                            creator_id
                            reaction_type
                            created_at
                            updated_at
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_update', {}),
        )

    # * method: create_notification
    def create_notification(self,
                            user_id: str,
                            target_id: str,
                            text: str,
                            target_type: str = 'Project') -> dict:
        '''
        Send a notification to a user.

        :param user_id: The target user ID.
        :type user_id: str
        :param target_id: The target object ID.
        :type target_id: str
        :param text: The notification text.
        :type text: str
        :param target_type: The target type (Project or Post).
        :type target_type: str
        :return: The notification response data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($userId: ID!, $targetId: ID!, $text: String!, $targetType: NotificationTargetType!) {
                    create_notification (user_id: $userId, target_id: $targetId, text: $text, target_type: $targetType) {
                        text
                    }
                }
            """,
            variables={
                'userId': int(user_id),
                'targetId': int(target_id),
                'text': text,
                'targetType': target_type,
            },
            start_node=lambda data: data.get('create_notification', {}),
        )

    # * method: delete_update
    def delete_update(self, update_id: str) -> dict:
        '''
        Delete an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The deleted update data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($updateId: ID!) {
                    delete_update (id: $updateId) {
                        id
                    }
                }
            """,
            variables={'updateId': int(update_id)},
            start_node=lambda data: data.get('delete_update', {}),
        )

    # * method: edit_update
    def edit_update(self, update_id: str, body: str) -> dict:
        '''
        Edit the body of an update.

        :param update_id: The update ID.
        :type update_id: str
        :param body: The new update body text.
        :type body: str
        :return: The edited update data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($updateId: ID!, $body: String!) {
                    edit_update (id: $updateId, body: $body) {
                        id
                        body
                        text_body
                        creator_id
                        item_id
                        created_at
                        updated_at
                        edited_at
                    }
                }
            """,
            variables={'updateId': int(update_id), 'body': body},
            start_node=lambda data: data.get('edit_update') or {},
        )

    # * method: like_update
    def like_update(self, update_id: str, reaction_type: Optional[str] = None) -> dict:
        '''
        Like an update, optionally with a reaction type.

        :param update_id: The update ID.
        :type update_id: str
        :param reaction_type: Optional reaction type.
        :type reaction_type: Optional[str]
        :return: The liked update data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'updateId': int(update_id)}
        decl = ''
        arg = ''
        if reaction_type is not None:
            variables['reactionType'] = reaction_type
            decl = ', $reactionType: String'
            arg = ', reaction_type: $reactionType'

        # Execute the mutation.
        return self.execute_query(
            query=(
                'mutation ($updateId: ID!' + decl + ') {'
                ' like_update (update_id: $updateId' + arg + ') {'
                + self.UPDATE_FIELDS +
                ' } }'
            ),
            variables=variables,
            start_node=lambda data: data.get('like_update') or {},
        )

    # * method: unlike_update
    def unlike_update(self, update_id: str) -> dict:
        '''
        Remove the current user's reaction from an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The update data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query=(
                'mutation ($updateId: ID!) {'
                ' unlike_update (update_id: $updateId) {'
                + self.UPDATE_FIELDS +
                ' } }'
            ),
            variables={'updateId': int(update_id)},
            start_node=lambda data: data.get('unlike_update') or {},
        )

    # * method: pin_to_top
    def pin_to_top(self, update_id: str, item_id: Optional[str] = None) -> dict:
        '''
        Pin an update to the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The pinned update data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'updateId': int(update_id)}
        decl = ''
        arg = ''
        if item_id is not None:
            variables['itemId'] = int(item_id)
            decl = ', $itemId: ID'
            arg = ', item_id: $itemId'

        # Execute the mutation.
        return self.execute_query(
            query=(
                'mutation ($updateId: ID!' + decl + ') {'
                ' pin_to_top (id: $updateId' + arg + ') {'
                + self.UPDATE_FIELDS +
                ' } }'
            ),
            variables=variables,
            start_node=lambda data: data.get('pin_to_top') or {},
        )

    # * method: unpin_from_top
    def unpin_from_top(self, update_id: str, item_id: Optional[str] = None) -> dict:
        '''
        Unpin an update from the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The unpinned update data.
        :rtype: dict
        '''

        # Build variables, omitting unset optional arguments.
        variables = {'updateId': int(update_id)}
        decl = ''
        arg = ''
        if item_id is not None:
            variables['itemId'] = int(item_id)
            decl = ', $itemId: ID'
            arg = ', item_id: $itemId'

        # Execute the mutation.
        return self.execute_query(
            query=(
                'mutation ($updateId: ID!' + decl + ') {'
                ' unpin_from_top (id: $updateId' + arg + ') {'
                + self.UPDATE_FIELDS +
                ' } }'
            ),
            variables=variables,
            start_node=lambda data: data.get('unpin_from_top') or {},
        )
