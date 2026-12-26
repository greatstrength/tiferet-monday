"""Tiferet Monday Doc Context"""

# *** imports

# ** core
from typing import List, Optional

# ** app
from .settings import MondayContext
from ..domain.doc import Document, DocumentBlock
from ..events.doc import QueryDocBlocks


# *** contexts

# ** context: doc_context
class DocContext(MondayContext):
    '''
    Context-as-client for a Monday.com doc.
    Wraps a Document domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: _document
    _document: Document

    # * init
    def __init__(self, document: Document, api_key: str, **kwargs):
        '''
        Initialize the doc context.

        :param document: The document domain object.
        :type document: Document
        :param api_key: The Monday.com API key.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Set the document domain object.
        self._document = document

    # * property: id
    @property
    def id(self) -> str:
        '''The document ID.'''
        return self._document.id

    # * property: object_id
    @property
    def object_id(self) -> Optional[str]:
        '''The identifier that appears in the doc URL.'''
        return self._document.object_id

    # * property: name
    @property
    def name(self) -> str:
        '''The document name.'''
        return self._document.name

    # * property: doc_kind
    @property
    def doc_kind(self) -> Optional[str]:
        '''The document kind.'''
        return self._document.doc_kind

    # * property: workspace_id
    @property
    def workspace_id(self) -> Optional[str]:
        '''The workspace ID containing the document.'''
        return self._document.workspace_id

    # * property: doc_folder_id
    @property
    def doc_folder_id(self) -> Optional[str]:
        '''The folder ID containing the document.'''
        return self._document.doc_folder_id

    # * property: url
    @property
    def url(self) -> Optional[str]:
        '''The direct URL of the document.'''
        return self._document.url

    # * property: relative_url
    @property
    def relative_url(self) -> Optional[str]:
        '''The relative URL of the document.'''
        return self._document.relative_url

    # * property: document
    @property
    def document(self) -> Document:
        '''The wrapped document domain object.'''
        return self._document

    # * method: _wrap_document
    def _wrap_document(self, document: Document) -> 'DocContext':
        '''
        Wrap a document domain object in a doc context bound to the same services.

        :param document: The document domain object.
        :type document: Document
        :return: The doc context.
        :rtype: DocContext
        '''

        # Return a doc context bound to the same services.
        return DocContext(
            document=document,
            api_key=self._api_key,
            doc_service=self._doc_service,
        )

    # * method: get_blocks
    def get_blocks(self, limit: int = None, page: int = None) -> List[DocumentBlock]:
        '''
        Query the content blocks of this doc.

        :param limit: Optional number of blocks to retrieve.
        :type limit: int
        :param page: Optional page number.
        :type page: int
        :return: List of document blocks.
        :rtype: List[DocumentBlock]
        '''

        # Execute the query doc blocks event.
        event = QueryDocBlocks(doc_service=self._doc_service)
        return event.execute(doc_id=self.id, limit=limit, page=page)
