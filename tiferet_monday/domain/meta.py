"""Tiferet Monday Meta Domain Objects"""

# *** imports

# ** core
from typing import Any, Optional

# ** infra
from pydantic import Field

# ** app
from .settings import MondayDomainObject


# *** models

# ** model: complexity
class Complexity(MondayDomainObject):
    '''
    Represents the Monday.com API complexity budget for a request.
    '''

    # * attribute: before
    before: Optional[int] = Field(
        default=None,
        description='The complexity budget available before the request.'
    )

    # * attribute: after
    after: Optional[int] = Field(
        default=None,
        description='The complexity budget remaining after the request.'
    )

    # * attribute: query
    query: Optional[int] = Field(
        default=None,
        description='The complexity cost of the request.'
    )

    # * attribute: reset_in_x_seconds
    reset_in_x_seconds: Optional[int] = Field(
        default=None,
        description='The number of seconds until the complexity budget resets.'
    )


# ** model: api_version
class ApiVersion(MondayDomainObject):
    '''
    Represents a Monday.com API version.
    '''

    # * attribute: value
    value: Optional[str] = Field(
        default=None,
        description='The API version value (e.g. 2026-10).'
    )

    # * attribute: display_name
    display_name: Optional[str] = Field(
        default=None,
        description='The display name of the API version.'
    )

    # * attribute: kind
    kind: Optional[str] = Field(
        default=None,
        description='The API version kind (current / deprecated / dev / maintenance / old__maintenance / old_previous_maintenance / previous_maintenance / release_candidate).'
    )


# ** model: async_job_result
class AsyncJobResult(MondayDomainObject):
    '''
    Represents structured result data for a completed or partially completed async operation.
    '''

    # * attribute: total
    total: Optional[int] = Field(
        default=None,
        description='The total number of items in the operation.'
    )

    # * attribute: succeeded
    succeeded: Optional[int] = Field(
        default=None,
        description='The number of successfully processed items.'
    )

    # * attribute: failed
    failed: Optional[int] = Field(
        default=None,
        description='The number of items that failed.'
    )

    # * attribute: details
    details: Optional[Any] = Field(
        default=None,
        description='Operation-specific details (failed item IDs, report URLs, etc.).'
    )


# ** model: async_job_status
class AsyncJobStatus(MondayDomainObject):
    '''
    Represents status information for an async job.
    '''

    # * attribute: id
    id: Optional[str] = Field(
        default=None,
        description='The unique job identifier.'
    )

    # * attribute: status
    status: Optional[str] = Field(
        default=None,
        description='The current job status (PENDING / RUNNING / COMPLETED / FAILED / EXPIRED / CANCELLED).'
    )

    # * attribute: created_at
    created_at: Optional[str] = Field(
        default=None,
        description='When the job was created (ISO 8601).'
    )

    # * attribute: updated_at
    updated_at: Optional[str] = Field(
        default=None,
        description='When the job was last updated (ISO 8601).'
    )

    # * attribute: error
    error: Optional[str] = Field(
        default=None,
        description='The error description if the job failed.'
    )

    # * attribute: result
    result: Optional[AsyncJobResult] = Field(
        default=None,
        description='The structured result data for completed or partially completed operations.'
    )
