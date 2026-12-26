"""Tiferet Monday Update Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, Dict, List, Optional

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: update_service
class UpdateService(MondayService):
    '''
    Service interface for update and notification Monday.com API operations.
    '''

    # * method: query_updates
    @abstractmethod
    def query_updates(self,
                      item_id: str = None,
                      limit: int = 25,
                      page: int = 1,
                      ids: Optional[List[str]] = None,
                      from_date: Optional[str] = None,
                      to_date: Optional[str] = None) -> List[dict]:
        '''
        Query updates (comments), optionally filtered by item, update IDs, or creation date.

        :param item_id: Optional item ID to filter updates.
        :type item_id: str
        :param limit: Number of updates to retrieve.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param ids: Optional update IDs to filter.
        :type ids: Optional[List[str]]
        :param from_date: Optional inclusive start date (ISO 8601, YYYY-MM-DD or YYYY-MM-DDTHH:mm). Applied to the global updates query.
        :type from_date: Optional[str]
        :param to_date: Optional inclusive end date (ISO 8601, YYYY-MM-DD or YYYY-MM-DDTHH:mm). Applied to the global updates query.
        :type to_date: Optional[str]
        :return: List of update data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: create_update
    @abstractmethod
    def create_update(self,
                      item_id: str,
                      body: str,
                      parent_id: str = None,
                      mentions_list: Optional[List[Dict[str, Any]]] = None,
                      original_creation_date: Optional[str] = None,
                      use_app_info: Optional[bool] = None) -> dict:
        '''
        Create an update (comment) on an item, optionally as a reply.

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
        raise NotImplementedError()

    # * method: create_notification
    @abstractmethod
    def create_notification(self,
                            user_id: str,
                            target_id: str,
                            text: str,
                            target_type: str = 'Project') -> dict:
        '''
        Send a notification to a user.

        :param user_id: The target user ID.
        :type user_id: str
        :param target_id: The target object ID (item/board for Project, update/reply for Post).
        :type target_id: str
        :param text: The notification text.
        :type text: str
        :param target_type: The target type (Project or Post).
        :type target_type: str
        :return: The notification response data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_update
    @abstractmethod
    def delete_update(self, update_id: str) -> dict:
        '''
        Delete an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The deleted update data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: edit_update
    @abstractmethod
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
        raise NotImplementedError()

    # * method: like_update
    @abstractmethod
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
        raise NotImplementedError()

    # * method: unlike_update
    @abstractmethod
    def unlike_update(self, update_id: str) -> dict:
        '''
        Remove the current user's reaction from an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The update data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: pin_to_top
    @abstractmethod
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
        raise NotImplementedError()

    # * method: unpin_from_top
    @abstractmethod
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
        raise NotImplementedError()
