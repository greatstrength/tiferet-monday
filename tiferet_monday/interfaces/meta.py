"""Tiferet Monday Meta Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import List

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: meta_service
class MetaService(MondayService):
    '''
    Service interface for Monday.com API meta operations.
    '''

    # * method: get_complexity
    @abstractmethod
    def get_complexity(self) -> dict:
        '''
        Query the complexity budget for the request.

        :return: The complexity data dict.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: get_version
    @abstractmethod
    def get_version(self) -> dict:
        '''
        Query the API version used by the request.

        :return: The API version data dict.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: get_versions
    @abstractmethod
    def get_versions(self) -> List[dict]:
        '''
        Query the available API versions.

        :return: List of API version data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()


    # * method: get_job_status
    @abstractmethod
    def get_job_status(self, job_id: str) -> dict:
        '''
        Query the status of an async job.

        :param job_id: The job ID.
        :type job_id: str
        :return: The async job status data dict.
        :rtype: dict
        '''
        raise NotImplementedError()
