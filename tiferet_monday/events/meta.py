"""Tiferet Monday Meta Events"""

# *** imports

# ** core
from typing import List

# ** app
from .settings import MondayEvent
from ..interfaces.meta import MetaService
from ..domain.meta import Complexity, ApiVersion


# *** events

# ** event: get_complexity
class GetComplexity(MondayEvent):
    '''
    Event to retrieve the complexity budget for a request.
    '''

    # * attribute: meta_service
    meta_service: MetaService

    # * init
    def __init__(self, meta_service: MetaService):
        '''
        Initialize the GetComplexity event.

        :param meta_service: The meta service.
        :type meta_service: MetaService
        '''

        # Set the meta service dependency.
        self.meta_service = meta_service

    # * method: execute
    def execute(self, **kwargs) -> Complexity:
        '''
        Retrieve the complexity budget.

        :return: The Complexity domain object.
        :rtype: Complexity
        '''

        # Query complexity from the service.
        data = self.meta_service.get_complexity()

        # Return the complexity domain object.
        return Complexity.model_validate(data or {})


# ** event: get_api_version
class GetApiVersion(MondayEvent):
    '''
    Event to retrieve the API version used by the request.
    '''

    # * attribute: meta_service
    meta_service: MetaService

    # * init
    def __init__(self, meta_service: MetaService):
        '''
        Initialize the GetApiVersion event.

        :param meta_service: The meta service.
        :type meta_service: MetaService
        '''

        # Set the meta service dependency.
        self.meta_service = meta_service

    # * method: execute
    def execute(self, **kwargs) -> ApiVersion:
        '''
        Retrieve the active API version.

        :return: The ApiVersion domain object.
        :rtype: ApiVersion
        '''

        # Query the API version from the service.
        data = self.meta_service.get_version()

        # Return the API version domain object.
        return ApiVersion.model_validate(data or {})


# ** event: get_api_versions
class GetApiVersions(MondayEvent):
    '''
    Event to retrieve the available API versions.
    '''

    # * attribute: meta_service
    meta_service: MetaService

    # * init
    def __init__(self, meta_service: MetaService):
        '''
        Initialize the GetApiVersions event.

        :param meta_service: The meta service.
        :type meta_service: MetaService
        '''

        # Set the meta service dependency.
        self.meta_service = meta_service

    # * method: execute
    def execute(self, **kwargs) -> List[ApiVersion]:
        '''
        Retrieve the available API versions.

        :return: List of ApiVersion domain objects.
        :rtype: List[ApiVersion]
        '''

        # Query the API versions from the service.
        data = self.meta_service.get_versions()

        # Return API version domain objects.
        return [ApiVersion.model_validate(v) for v in (data or [])]
