"""Tiferet Monday Update Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..interfaces.update import UpdateService
from ..domain.item import Update
from ..mappers.item import UpdateMondayObject


# *** events

# ** event: query_updates
class QueryUpdates(MondayEvent):
    '''
    Event to query updates (comments) from Monday.com.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the QueryUpdates event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self,
                item_id: str = None,
                limit: int = 25,
                page: int = 1,
                ids: Optional[List[str]] = None,
                from_date: Optional[str] = None,
                to_date: Optional[str] = None,
                **kwargs) -> List[Update]:
        '''
        Query updates. Returns Update domain objects.

        :param item_id: Optional item ID to filter.
        :type item_id: str
        :param limit: Number of updates.
        :type limit: int
        :param page: Page number.
        :type page: int
        :param ids: Optional update IDs to filter.
        :type ids: Optional[List[str]]
        :param from_date: Optional inclusive start date (ISO 8601).
        :type from_date: Optional[str]
        :param to_date: Optional inclusive end date (ISO 8601).
        :type to_date: Optional[str]
        :return: List of Update domain objects.
        :rtype: List[Update]
        '''

        # Query updates from the service.
        data = self.update_service.query_updates(
            item_id=item_id,
            limit=limit,
            page=page,
            ids=ids,
            from_date=from_date,
            to_date=to_date,
        )

        # Return update domain objects.
        return [UpdateMondayObject.model_validate(u).map() for u in data]


# ** event: create_update
class CreateUpdate(MondayEvent):
    '''
    Event to create an update (comment) on an item.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the CreateUpdate event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self,
                item_id: str,
                body: str,
                parent_id: str = None,
                mentions_list: Optional[List[Dict[str, Any]]] = None,
                original_creation_date: Optional[str] = None,
                use_app_info: Optional[bool] = None,
                **kwargs) -> Update:
        '''
        Create an update on an item.

        :param item_id: The item ID.
        :type item_id: str
        :param body: The update body text.
        :type body: str
        :param parent_id: Optional parent update ID (for replies).
        :type parent_id: str
        :param mentions_list: Optional mentions, each with id and type.
        :type mentions_list: Optional[List[Dict[str, Any]]]
        :param original_creation_date: Optional original creation date of the update.
        :type original_creation_date: Optional[str]
        :param use_app_info: Optional flag to use app info for the post creator.
        :type use_app_info: Optional[bool]
        :return: The created Update domain object.
        :rtype: Update
        '''

        # Create the update via the service.
        data = self.update_service.create_update(
            item_id=item_id,
            body=body,
            parent_id=parent_id,
            mentions_list=mentions_list,
            original_creation_date=original_creation_date,
            use_app_info=use_app_info,
        )

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()


# ** event: create_notification
class CreateNotification(MondayEvent):
    '''
    Event to send a notification to a user.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the CreateNotification event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self,
                user_id: str,
                target_id: str,
                text: str,
                target_type: str = 'Project',
                **kwargs) -> dict:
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

        # Create the notification via the service.
        return self.update_service.create_notification(
            user_id=user_id,
            target_id=target_id,
            text=text,
            target_type=target_type,
        )


# ** event: delete_update
class DeleteUpdate(MondayEvent):
    '''
    Event to delete an update.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the DeleteUpdate event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, **kwargs) -> dict:
        '''
        Delete an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The deleted update data.
        :rtype: dict
        '''

        # Delete the update via the service.
        return self.update_service.delete_update(update_id=update_id)


# ** event: edit_update
class EditUpdate(MondayEvent):
    '''
    Event to edit the body of an update.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the EditUpdate event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, body: str, **kwargs) -> Update:
        '''
        Edit the body of an update.

        :param update_id: The update ID.
        :type update_id: str
        :param body: The new update body text.
        :type body: str
        :return: The edited Update domain object.
        :rtype: Update
        '''

        # Edit the update via the service.
        data = self.update_service.edit_update(update_id=update_id, body=body)

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()


# ** event: like_update
class LikeUpdate(MondayEvent):
    '''
    Event to like an update.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the LikeUpdate event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, reaction_type: Optional[str] = None, **kwargs) -> Update:
        '''
        Like an update, optionally with a reaction type.

        :param update_id: The update ID.
        :type update_id: str
        :param reaction_type: Optional reaction type.
        :type reaction_type: Optional[str]
        :return: The liked Update domain object.
        :rtype: Update
        '''

        # Like the update via the service.
        data = self.update_service.like_update(update_id=update_id, reaction_type=reaction_type)

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()


# ** event: unlike_update
class UnlikeUpdate(MondayEvent):
    '''
    Event to remove the current user's reaction from an update.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the UnlikeUpdate event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, **kwargs) -> Update:
        '''
        Remove the current user's reaction from an update.

        :param update_id: The update ID.
        :type update_id: str
        :return: The Update domain object.
        :rtype: Update
        '''

        # Unlike the update via the service.
        data = self.update_service.unlike_update(update_id=update_id)

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()


# ** event: pin_update_to_top
class PinUpdateToTop(MondayEvent):
    '''
    Event to pin an update to the top of an item.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the PinUpdateToTop event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, item_id: Optional[str] = None, **kwargs) -> Update:
        '''
        Pin an update to the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The pinned Update domain object.
        :rtype: Update
        '''

        # Pin the update via the service.
        data = self.update_service.pin_to_top(update_id=update_id, item_id=item_id)

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()


# ** event: unpin_update_from_top
class UnpinUpdateFromTop(MondayEvent):
    '''
    Event to unpin an update from the top of an item.
    '''

    # * attribute: update_service
    update_service: UpdateService

    # * init
    def __init__(self, update_service: UpdateService):
        '''
        Initialize the UnpinUpdateFromTop event.

        :param update_service: The update service.
        :type update_service: UpdateService
        '''

        # Set the update service dependency.
        self.update_service = update_service

    # * method: execute
    def execute(self, update_id: str, item_id: Optional[str] = None, **kwargs) -> Update:
        '''
        Unpin an update from the top of an item.

        :param update_id: The update ID.
        :type update_id: str
        :param item_id: Optional item ID.
        :type item_id: Optional[str]
        :return: The unpinned Update domain object.
        :rtype: Update
        '''

        # Unpin the update via the service.
        data = self.update_service.unpin_from_top(update_id=update_id, item_id=item_id)

        # Return the update domain object.
        return UpdateMondayObject.model_validate(data).map()
