"""Tiferet Monday Doc Context"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayContext
from ..domain.doc import Document, DocumentBlock, ExportMarkdownResult, DocBlocksFromMarkdownResult
from ..events.doc import (
    QueryDocBlocks,
    UpdateDocName,
    DuplicateDoc,
    DeleteDoc,
    CreateDocBlock,
    CreateDocBlocks,
    UpdateDocBlock,
    DeleteDocBlock,
    DeleteDocBlocks,
    ExportMarkdownFromDoc,
    AddContentToDocFromMarkdown,
)


# *** contexts

# ** context: doc_context
class DocContext(MondayContext):
    '''
    Context-as-client for a Monday.com doc.
    Wraps a Document domain object and exposes domain behaviors as methods.
    Each method triggers a domain event via injected services.
    '''

    # * attribute: domain_type
    domain_type = Document

    # * attribute: domain
    domain: Document

    # * init
    def __init__(self, document: Document = None, api_key: str = None, **kwargs):
        '''
        Initialize the doc context.

        :param document: The document domain object. Omit it only when from_domain binds the object.
        :type document: Document
        :param api_key: The Monday.com API key. Required.
        :type api_key: str
        '''

        # Initialize the parent context.
        super().__init__(api_key, **kwargs)

        # Bind the document domain object.
        self.domain = document

    # * property: id
    @property
    def id(self) -> str:
        '''The document ID.'''
        return self.domain.id

    # * property: object_id
    @property
    def object_id(self) -> Optional[str]:
        '''The identifier that appears in the doc URL.'''
        return self.domain.object_id

    # * property: name
    @property
    def name(self) -> str:
        '''The document name.'''
        return self.domain.name

    # * property: doc_kind
    @property
    def doc_kind(self) -> Optional[str]:
        '''The document kind.'''
        return self.domain.doc_kind

    # * property: workspace_id
    @property
    def workspace_id(self) -> Optional[str]:
        '''The workspace ID containing the document.'''
        return self.domain.workspace_id

    # * property: doc_folder_id
    @property
    def doc_folder_id(self) -> Optional[str]:
        '''The folder ID containing the document.'''
        return self.domain.doc_folder_id

    # * property: url
    @property
    def url(self) -> Optional[str]:
        '''The direct URL of the document.'''
        return self.domain.url

    # * property: relative_url
    @property
    def relative_url(self) -> Optional[str]:
        '''The relative URL of the document.'''
        return self.domain.relative_url

    # * property: document
    @property
    def document(self) -> Document:
        '''The wrapped document domain object.'''
        return self.domain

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

    # * method: update_name
    def update_name(self, name: str) -> 'DocContext':
        '''
        Update the name of this doc.

        :param name: The new document name.
        :type name: str
        :return: The updated doc context.
        :rtype: DocContext
        '''

        # Execute the update doc name event.
        event = UpdateDocName(doc_service=self._doc_service)
        document = event.execute(doc_id=self.id, name=name)

        # Return the updated doc context.
        return self._wrap_document(document)

    # * method: duplicate
    def duplicate(self, duplicate_type: str = None) -> 'DocContext':
        '''
        Duplicate this doc.

        :param duplicate_type: Optional duplication type (duplicate_doc_with_content / duplicate_doc_with_content_and_updates).
        :type duplicate_type: str
        :return: The duplicated doc context.
        :rtype: DocContext
        '''

        # Execute the duplicate doc event.
        event = DuplicateDoc(doc_service=self._doc_service)
        document = event.execute(doc_id=self.id, duplicate_type=duplicate_type)

        # Return the duplicated doc context.
        return self._wrap_document(document)

    # * method: delete
    def delete(self) -> 'DocContext':
        '''
        Delete this doc.

        :return: The deleted doc context when the mutation payload describes it, otherwise this doc context.
        :rtype: DocContext
        '''

        # Execute the delete doc event.
        event = DeleteDoc(doc_service=self._doc_service)
        document = event.execute(doc_id=self.id)

        # Return this doc context when the payload is only a confirmation.
        if document is None:
            return self

        # Return the deleted doc context.
        return self._wrap_document(document)

    # * method: create_block
    def create_block(self,
                     block_type: str,
                     content: Any,
                     after_block_id: str = None,
                     parent_block_id: str = None) -> DocumentBlock:
        '''
        Create a content block in this doc.

        :param block_type: The block content type (DocBlockContentType).
        :type block_type: str
        :param content: The block content, as a dict, list, or pre-serialized JSON string.
        :type content: Any
        :param after_block_id: Optional block ID to insert the new block after.
        :type after_block_id: str
        :param parent_block_id: Optional parent block ID for nested blocks.
        :type parent_block_id: str
        :return: The created document block.
        :rtype: DocumentBlock
        '''

        # Execute the create doc block event.
        event = CreateDocBlock(doc_service=self._doc_service)
        return event.execute(
            doc_id=self.id,
            block_type=block_type,
            content=content,
            after_block_id=after_block_id,
            parent_block_id=parent_block_id,
        )

    # * method: create_blocks
    def create_blocks(self, blocks_input: List[dict], after_block_id: str = None) -> List[DocumentBlock]:
        '''
        Create multiple content blocks in this doc.

        :param blocks_input: The CreateBlockInput entries.
        :type blocks_input: List[dict]
        :param after_block_id: Optional block ID to insert the new blocks after.
        :type after_block_id: str
        :return: List of created document blocks.
        :rtype: List[DocumentBlock]
        '''

        # Execute the create doc blocks event.
        event = CreateDocBlocks(doc_service=self._doc_service)
        return event.execute(doc_id=self.id, blocks_input=blocks_input, after_block_id=after_block_id)

    # * method: update_block
    def update_block(self, block_id: str, content: Any) -> DocumentBlock:
        '''
        Update the content of a block in this doc.

        :param block_id: The block ID.
        :type block_id: str
        :param content: The new block content, as a dict, list, or pre-serialized JSON string.
        :type content: Any
        :return: The updated document block.
        :rtype: DocumentBlock
        '''

        # Execute the update doc block event.
        event = UpdateDocBlock(doc_service=self._doc_service)
        return event.execute(block_id=block_id, content=content)

    # * method: delete_block
    def delete_block(self, block_id: str) -> Dict[str, Any]:
        '''
        Delete a block in this doc.

        :param block_id: The block ID.
        :type block_id: str
        :return: The deleted document block data (id).
        :rtype: Dict[str, Any]
        '''

        # Execute the delete doc block event.
        event = DeleteDocBlock(doc_service=self._doc_service)
        return event.execute(block_id=block_id)

    # * method: delete_blocks
    def delete_blocks(self, block_ids: List[str]) -> List[Dict[str, Any]]:
        '''
        Delete multiple blocks in this doc.

        :param block_ids: The block IDs to delete.
        :type block_ids: List[str]
        :return: List of deleted document block data dicts (id).
        :rtype: List[Dict[str, Any]]
        '''

        # Execute the delete doc blocks event.
        event = DeleteDocBlocks(doc_service=self._doc_service)
        return event.execute(block_ids=block_ids)

    # * method: export_markdown
    def export_markdown(self, block_ids: List[str] = None) -> ExportMarkdownResult:
        '''
        Export the content of this doc as markdown.

        :param block_ids: Optional block IDs to export. Exports the whole doc when omitted.
        :type block_ids: List[str]
        :return: The export markdown result.
        :rtype: ExportMarkdownResult
        '''

        # Execute the export markdown from doc event.
        event = ExportMarkdownFromDoc(doc_service=self._doc_service)
        return event.execute(doc_id=self.id, block_ids=block_ids)

    # * method: add_markdown
    def add_markdown(self, markdown: str, after_block_id: str = None) -> DocBlocksFromMarkdownResult:
        '''
        Add markdown content to this doc.

        :param markdown: The markdown content to add.
        :type markdown: str
        :param after_block_id: Optional block ID to insert the new content after.
        :type after_block_id: str
        :return: The doc blocks from markdown result.
        :rtype: DocBlocksFromMarkdownResult
        '''

        # Execute the add content to doc from markdown event.
        event = AddContentToDocFromMarkdown(doc_service=self._doc_service)
        return event.execute(doc_id=self.id, markdown=markdown, after_block_id=after_block_id)
