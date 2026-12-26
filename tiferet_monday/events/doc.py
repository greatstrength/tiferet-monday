"""Tiferet Monday Doc Events"""

# *** imports

# ** core
from typing import List, Optional

# ** app
from .settings import MondayEvent
from ..interfaces.doc import DocService
from ..domain.doc import Document, DocumentBlock


# *** events

# ** event: query_docs
class QueryDocs(MondayEvent):
    '''
    Event to query docs.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the QueryDocs event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self,
                ids: List[str] = None,
                object_ids: List[str] = None,
                workspace_ids: List[str] = None,
                limit: int = None,
                page: int = None,
                order_by: str = None,
                **kwargs) -> List[Document]:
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
        :return: List of documents.
        :rtype: List[Document]
        '''

        # Query docs from the service.
        data = self.doc_service.query_docs(
            ids=ids,
            object_ids=object_ids,
            workspace_ids=workspace_ids,
            limit=limit,
            page=page,
            order_by=order_by,
        )

        # Return document domain objects.
        return [Document.model_validate(doc) for doc in data]


# ** event: get_doc
class GetDoc(MondayEvent):
    '''
    Event to retrieve a doc by document ID.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the GetDoc event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, **kwargs) -> Optional[Document]:
        '''
        Retrieve a doc by its document ID.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The document, or None.
        :rtype: Optional[Document]
        '''

        # Query the doc from the service.
        docs = self.doc_service.query_docs(ids=[doc_id], limit=1)

        # Return None if not found.
        if not docs:
            return None

        # Return the document domain object.
        return Document.model_validate(docs[0])


# ** event: query_doc_blocks
class QueryDocBlocks(MondayEvent):
    '''
    Event to query the content blocks of a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the QueryDocBlocks event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, limit: int = None, page: int = None, **kwargs) -> List[DocumentBlock]:
        '''
        Query the content blocks of a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param limit: Optional number of blocks to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :return: List of document blocks.
        :rtype: List[DocumentBlock]
        '''

        # Query the doc blocks from the service.
        data = self.doc_service.query_doc_blocks(doc_id=doc_id, limit=limit, page=page)

        # Return document block domain objects.
        return [DocumentBlock.model_validate(block) for block in data]
