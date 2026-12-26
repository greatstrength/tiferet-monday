"""Tiferet Monday Doc Interfaces"""

# *** imports

# ** core
from abc import abstractmethod
from typing import Any, List, Optional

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

    # * method: create_doc
    @abstractmethod
    def create_doc(self, location: dict, doc_owner_ids: List[str] = None) -> dict:
        '''
        Create a doc in a workspace or on a board item column.

        :param location: The CreateDocInput location (workspace or board).
        :type location: dict
        :param doc_owner_ids: Optional user IDs to set as doc owners.
        :type doc_owner_ids: List[str]
        :return: The created document data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: update_doc_name
    @abstractmethod
    def update_doc_name(self, doc_id: str, name: str) -> Any:
        '''
        Update a doc name.

        :param doc_id: The document ID.
        :type doc_id: str
        :param name: The new document name.
        :type name: str
        :return: The parsed update_doc_name JSON payload.
        :rtype: Any
        '''
        raise NotImplementedError()

    # * method: duplicate_doc
    @abstractmethod
    def duplicate_doc(self, doc_id: str, duplicate_type: str = None) -> Any:
        '''
        Duplicate a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param duplicate_type: Optional duplication type (duplicate_doc_with_content / duplicate_doc_with_content_and_updates).
        :type duplicate_type: str
        :return: The parsed duplicate_doc JSON payload.
        :rtype: Any
        '''
        raise NotImplementedError()

    # * method: delete_doc
    @abstractmethod
    def delete_doc(self, doc_id: str) -> Any:
        '''
        Delete a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The parsed delete_doc JSON payload.
        :rtype: Any
        '''
        raise NotImplementedError()
