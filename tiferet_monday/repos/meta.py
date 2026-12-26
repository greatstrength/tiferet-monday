"""Tiferet Monday Meta Repos"""

# *** imports

# ** core
from typing import List

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.meta import MetaService


# *** repos

# ** repo: meta_v2_repository
class MetaV2Repository(MetaService, MondayApiV2Repository):
    '''
    Concrete MetaService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the meta repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: get_complexity
    def get_complexity(self) -> dict:
        '''
        Query the complexity budget for the request.

        :return: The complexity data dict.
        :rtype: dict
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query {
                    complexity {
                        before
                        after
                        query
                        reset_in_x_seconds
                    }
                }
            """,
            start_node=lambda data: data.get('complexity') or {},
        )

    # * method: get_version
    def get_version(self) -> dict:
        '''
        Query the API version used by the request.

        :return: The API version data dict.
        :rtype: dict
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query {
                    version {
                        value
                        display_name
                        kind
                    }
                }
            """,
            start_node=lambda data: data.get('version') or {},
        )

    # * method: get_versions
    def get_versions(self) -> List[dict]:
        '''
        Query the available API versions.

        :return: List of API version data dicts.
        :rtype: List[dict]
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query {
                    versions {
                        value
                        display_name
                        kind
                    }
                }
            """,
            start_node=lambda data: [v for v in (data.get('versions') or []) if v],
        )


    # * method: get_job_status
    def get_job_status(self, job_id: str) -> dict:
        '''
        Query the status of an async job.

        :param job_id: The job ID.
        :type job_id: str
        :return: The async job status data dict.
        :rtype: dict
        '''

        # Execute the query.
        return self.execute_query(
            query="""
                query ($jobId: ID!) {
                    job_status (job_id: $jobId) {
                        id
                        status
                        created_at
                        updated_at
                        error
                        result {
                            total
                            succeeded
                            failed
                            details
                        }
                    }
                }
            """,
            variables={'jobId': str(job_id)},
            start_node=lambda data: data.get('job_status') or {},
        )
