"""Tiferet Monday Doc Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import List, Optional

# ** app
from .settings import MondayService


# *** interfaces

# ** interface: doc_service
class DocService(MondayService):
    '''
    Service interface for doc and document block Monday.com API operations.
    '''

    # * method: query_docs
    @abstractmethod
    def query_docs(self,
                   ids: List[str] = None,
                   object_ids: List[str] = None,
                   workspace_ids: List[str] = None,
                   limit: int = None,
                   page: int = None,
                   order_by: str = None) -> List[dict]:
        '''
        Query docs, optionally filtered by document IDs, object IDs, or workspace IDs.

        :param ids: Optional document IDs.
        :type ids: List[str]
        :param object_ids: Optional object IDs (the identifiers that appear in doc URLs).
        :type object_ids: List[str]
        :param workspace_ids: Optional workspace IDs.
        :type workspace_ids: List[str]
        :param limit: Optional number of docs to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :param order_by: Optional ordering (created_at / used_at).
        :type order_by: str
        :return: List of document data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: query_doc_blocks
    @abstractmethod
    def query_doc_blocks(self, doc_id: str, limit: int = None, page: int = None) -> List[dict]:
        '''
        Query the content blocks of a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param limit: Optional number of blocks to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :return: List of document block data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()
