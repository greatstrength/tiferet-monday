"""Tiferet Monday Meta Events"""

# *** imports

# ** core
from typing import List

# ** app
from .core import MondayEvent
from ..interfaces.meta import MetaService
from ..domain.meta import Complexity, ApiVersion, AsyncJobStatus
from ..mappers.meta import ApiVersionMondayObject, AsyncJobStatusMondayObject, ComplexityMondayObject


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
        return ComplexityMondayObject.model_validate(data or {}).map()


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
        return ApiVersionMondayObject.model_validate(data or {}).map()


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
        return [ApiVersionMondayObject.model_validate(v).map() for v in (data or [])]


# ** event: get_job_status
class GetJobStatus(MondayEvent):
    '''
    Event to retrieve the status of an async job.
    '''

    # * attribute: meta_service
    meta_service: MetaService

    # * init
    def __init__(self, meta_service: MetaService):
        '''
        Initialize the GetJobStatus event.

        :param meta_service: The meta service.
        :type meta_service: MetaService
        '''

        # Set the meta service dependency.
        self.meta_service = meta_service

    # * method: execute
    def execute(self, job_id: str, **kwargs) -> AsyncJobStatus:
        '''
        Retrieve the status of an async job.

        :param job_id: The job ID.
        :type job_id: str
        :return: The AsyncJobStatus domain object.
        :rtype: AsyncJobStatus
        '''

        # Query the job status from the service.
        data = self.meta_service.get_job_status(job_id=job_id)

        # Return the async job status domain object.
        return AsyncJobStatusMondayObject.model_validate(data or {}).map()
