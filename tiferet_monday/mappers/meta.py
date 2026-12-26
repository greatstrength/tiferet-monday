"""Tiferet Monday Meta Mappers"""

# *** imports

# ** core
from typing import Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from ..domain.meta import (
    Complexity,
    ApiVersion,
    AsyncJobResult,
    AsyncJobStatus,
)

# *** mappers

# ** mapper: complexity_monday_object
class ComplexityMondayObject(Complexity, MondayObject):
    '''
    MondayObject for complexity payloads.
    '''

    pass

# ** mapper: api_version_monday_object
class ApiVersionMondayObject(ApiVersion, MondayObject):
    '''
    MondayObject for api version payloads.
    '''

    pass

# ** mapper: async_job_result_monday_object
class AsyncJobResultMondayObject(AsyncJobResult, MondayObject):
    '''
    MondayObject for async job result payloads.
    '''

    pass

# ** mapper: async_job_status_monday_object
class AsyncJobStatusMondayObject(AsyncJobStatus, MondayObject):
    '''
    MondayObject for async job status payloads.
    '''

    # * attribute: result
    result: Optional[AsyncJobResultMondayObject] = Field(
        default=None,
        description='The structured result data for completed or partially completed operations.'
    )
