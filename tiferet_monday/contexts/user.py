"""Tiferet Monday User Context"""

# *** imports

# ** core
from typing import List, Optional

# ** app
from .core import MondayContext
from ..domain.user import User, Team, PhotoUrl
from ..mappers.user import UserMondayObject
from ..events.user import GetTeams


# *** contexts

# ** context: user_context
class UserContext(MondayContext):
    '''
    Context-as-client for a Monday.com user.
    Wraps a User domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: domain_type
    domain_type = User

    # * attribute: domain
    domain: User

    # * init
    def __init__(self, user: User = None, api_key: str = None, **kwargs):
        '''
        Initialize the user context.

        :param user: The user domain object. Omit it only when from_domain binds the object.
        :type user: User
        :param api_key: The Monday.com API key. Required.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Bind the user domain object.
        self.domain = user

    # * method: from_api_data (static)
    @staticmethod
    def from_api_data(data: dict, api_key: str, **kwargs) -> 'UserContext':
        '''
        Create a UserContext from raw Monday.com API response data.

        :param data: The raw API data dict.
        :type data: dict
        :param api_key: The Monday.com API key.
        :type api_key: str
        :return: The UserContext.
        :rtype: UserContext
        '''

        # Create the user domain object.
        user = UserMondayObject.model_validate(data).map()

        # Return the user context.
        return UserContext(user=user, api_key=api_key, **kwargs)

    # * property: id
    @property
    def id(self) -> str:
        '''The user ID.'''
        return self.domain.id

    # * property: name
    @property
    def name(self) -> str:
        '''The user name.'''
        return self.domain.name

    # * property: email
    @property
    def email(self) -> Optional[str]:
        '''The user email.'''
        return self.domain.email

    # * property: title
    @property
    def title(self) -> Optional[str]:
        '''The user title.'''
        return self.domain.title

    # * property: is_admin
    @property
    def is_admin(self) -> Optional[bool]:
        '''Whether the user is an admin.'''
        return self.domain.is_admin

    # * property: is_guest
    @property
    def is_guest(self) -> Optional[bool]:
        '''Whether the user is a guest.'''
        return self.domain.is_guest

    # * property: enabled
    @property
    def enabled(self) -> Optional[bool]:
        '''Whether the user is enabled.'''
        return self.domain.enabled

    # * property: photo_original
    @property
    def photo_original(self) -> Optional[str]:
        '''The user photo URL (original size).'''
        return self.domain.photo_original

    # * property: photo_url
    @property
    def photo_url(self) -> Optional[PhotoUrl]:
        '''The user photo URLs by size.'''
        return self.domain.photo_url

    # * property: kind
    @property
    def kind(self) -> Optional[str]:
        '''The user kind.'''
        return self.domain.kind

    # * property: status
    @property
    def status(self) -> Optional[str]:
        '''The user status.'''
        return self.domain.status

    # * method: get_teams
    def get_teams(self) -> List[Team]:
        '''
        Query teams that this user belongs to.

        Note: The Monday.com API does not support filtering teams by user
        at the query level. This method queries all teams and is provided
        as a convenience. For user-specific teams, nest teams inside a
        users query at the API repository level.

        :return: List of Team domain objects.
        :rtype: List[Team]
        '''

        # Execute the get teams event.
        event = GetTeams(user_service=self._user_service)
        return event.execute()

    # * method: __repr__
    def __repr__(self) -> str:
        '''String representation.'''
        return f'UserContext(id={self.id}, name={self.name})'
