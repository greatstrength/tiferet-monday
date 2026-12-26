"""Tiferet Monday Doc Events"""

# *** imports

# ** core
from typing import Any, Dict, List, Optional

# ** app
from .core import MondayEvent
from ..assets import error
from ..interfaces.doc import DocService
from ..domain.doc import (
    Document,
    DocumentBlock,
    ExportMarkdownResult,
    DocBlocksFromMarkdownResult,
    ImportDocFromHtmlResult,
)
from ..mappers.doc import (
    DocBlocksFromMarkdownResultMondayObject,
    DocumentBlockMondayObject,
    DocumentMondayObject,
    ExportMarkdownResultMondayObject,
    ImportDocFromHtmlResultMondayObject,
)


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
        return [DocumentMondayObject.model_validate(doc).map() for doc in data]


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
        return DocumentMondayObject.model_validate(docs[0]).map()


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
        return [DocumentBlockMondayObject.model_validate(block).map() for block in data]


# *** helpers

# ** helper: document_from_json_payload
def document_from_json_payload(payload: Any) -> Optional[Dict[str, Any]]:
    '''
    Extract document data from a doc mutation JSON scalar payload.
    Accepts the document itself or a payload nesting it under doc or document.

    :param payload: The parsed JSON scalar payload.
    :type payload: Any
    :return: The document data dict when the payload describes a document, otherwise None.
    :rtype: Optional[Dict[str, Any]]
    '''

    # Unwrap a nested document.
    candidate = payload
    if isinstance(payload, dict):
        for key in ('doc', 'document'):
            if isinstance(payload.get(key), dict):
                candidate = payload[key]
                break

    # Return the candidate when it describes a document.
    if isinstance(candidate, dict) and candidate.get('id') is not None and candidate.get('name') is not None:
        return candidate
    return None


# ** helper: document_id_from_json_payload
def document_id_from_json_payload(payload: Any) -> Optional[str]:
    '''
    Extract a document ID from a doc mutation JSON scalar payload.
    Accepts a bare ID, or a dict carrying id, doc_id, or docId (optionally nested under doc or document).

    :param payload: The parsed JSON scalar payload.
    :type payload: Any
    :return: The document ID, or None when the payload carries none.
    :rtype: Optional[str]
    '''

    # Accept a bare ID.
    if isinstance(payload, (str, int)) and not isinstance(payload, bool):
        return str(payload)
    if not isinstance(payload, dict):
        return None

    # Unwrap a nested document.
    for key in ('doc', 'document'):
        if isinstance(payload.get(key), dict):
            payload = payload[key]
            break

    # Look for a document ID under the known keys.
    for key in ('id', 'doc_id', 'docId'):
        if payload.get(key) is not None:
            return str(payload[key])
    return None


# *** events: doc lifecycle

# ** event: create_doc
class CreateDoc(MondayEvent):
    '''
    Event to create a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the CreateDoc event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, location: dict, doc_owner_ids: List[str] = None, **kwargs) -> Document:
        '''
        Create a doc in a workspace or on a board item column.

        :param location: The CreateDocInput location (workspace or board).
        :type location: dict
        :param doc_owner_ids: Optional user IDs to set as doc owners.
        :type doc_owner_ids: List[str]
        :return: The created document.
        :rtype: Document
        '''

        # Create the doc via the service.
        data = self.doc_service.create_doc(location=location, doc_owner_ids=doc_owner_ids)

        # Return the document domain object.
        return DocumentMondayObject.model_validate(data).map()


# ** event: update_doc_name
class UpdateDocName(MondayEvent):
    '''
    Event to update a doc name.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the UpdateDocName event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, name: str, **kwargs) -> Document:
        '''
        Update a doc name.
        update_doc_name returns a JSON scalar. When that payload is not a document,
        the doc is re-read so callers receive a Document domain object.

        :param doc_id: The document ID.
        :type doc_id: str
        :param name: The new document name.
        :type name: str
        :return: The updated document.
        :rtype: Document
        '''

        # Update the doc name via the service.
        data = self.doc_service.update_doc_name(doc_id=doc_id, name=name)

        # Use the JSON payload when it already describes a document.
        candidate = document_from_json_payload(data)
        if candidate is not None:
            return DocumentMondayObject.model_validate(candidate).map()

        # Re-read the doc when the JSON payload is only a confirmation.
        docs = self.doc_service.query_docs(ids=[doc_id], limit=1)
        self.verify(
            bool(docs),
            error.DOCUMENT_NOT_FOUND_ID,
            f'Doc {doc_id} was not found after update.',
            doc_id=doc_id,
        )
        return DocumentMondayObject.model_validate(docs[0]).map()


# ** event: duplicate_doc
class DuplicateDoc(MondayEvent):
    '''
    Event to duplicate a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the DuplicateDoc event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, duplicate_type: str = None, **kwargs) -> Document:
        '''
        Duplicate a doc.
        duplicate_doc returns a JSON scalar. When that payload is not a document,
        the duplicated doc is read by the ID carried in the payload.

        :param doc_id: The document ID.
        :type doc_id: str
        :param duplicate_type: Optional duplication type (duplicate_doc_with_content / duplicate_doc_with_content_and_updates).
        :type duplicate_type: str
        :return: The duplicated document.
        :rtype: Document
        '''

        # Duplicate the doc via the service.
        data = self.doc_service.duplicate_doc(doc_id=doc_id, duplicate_type=duplicate_type)

        # Use the JSON payload when it already describes a document.
        candidate = document_from_json_payload(data)
        if candidate is not None:
            return DocumentMondayObject.model_validate(candidate).map()

        # Read the duplicated doc by the ID carried in the payload.
        new_id = document_id_from_json_payload(data)
        self.verify(
            new_id is not None,
            error.DOCUMENT_DUPLICATE_ID_MISSING_ID,
            f'Duplicated doc ID was not returned for doc {doc_id}.',
            doc_id=doc_id,
        )
        docs = self.doc_service.query_docs(ids=[new_id], limit=1)
        self.verify(
            bool(docs),
            error.DOCUMENT_NOT_FOUND_ID,
            f'Duplicated doc {new_id} was not found.',
            doc_id=new_id,
        )
        return DocumentMondayObject.model_validate(docs[0]).map()


# ** event: delete_doc
class DeleteDoc(MondayEvent):
    '''
    Event to delete a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the DeleteDoc event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, **kwargs) -> Optional[Document]:
        '''
        Delete a doc.
        delete_doc returns a JSON scalar. The deleted document is returned when the payload
        describes it, otherwise None.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The deleted document, or None when the payload is only a confirmation.
        :rtype: Optional[Document]
        '''

        # Delete the doc via the service.
        data = self.doc_service.delete_doc(doc_id=doc_id)

        # Return the deleted document when the JSON payload describes it.
        candidate = document_from_json_payload(data)
        if candidate is not None:
            return DocumentMondayObject.model_validate(candidate).map()
        return None


# *** events: doc blocks

# ** event: create_doc_block
class CreateDocBlock(MondayEvent):
    '''
    Event to create a content block in a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the CreateDocBlock event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self,
                doc_id: str,
                block_type: str,
                content: Any,
                after_block_id: str = None,
                parent_block_id: str = None,
                **kwargs) -> DocumentBlock:
        '''
        Create a content block in a doc.

        :param doc_id: The document ID.
        :type doc_id: str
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

        # Create the block via the service.
        data = self.doc_service.create_doc_block(
            doc_id=doc_id,
            block_type=block_type,
            content=content,
            after_block_id=after_block_id,
            parent_block_id=parent_block_id,
        )

        # Return the document block domain object.
        return DocumentBlockMondayObject.model_validate(data).map()


# ** event: create_doc_blocks
class CreateDocBlocks(MondayEvent):
    '''
    Event to create multiple content blocks in a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the CreateDocBlocks event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, blocks_input: List[dict], after_block_id: str = None, **kwargs) -> List[DocumentBlock]:
        '''
        Create multiple content blocks in a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param blocks_input: The CreateBlockInput entries.
        :type blocks_input: List[dict]
        :param after_block_id: Optional block ID to insert the new blocks after.
        :type after_block_id: str
        :return: List of created document blocks.
        :rtype: List[DocumentBlock]
        '''

        # Create the blocks via the service.
        data = self.doc_service.create_doc_blocks(
            doc_id=doc_id,
            blocks_input=blocks_input,
            after_block_id=after_block_id,
        )

        # Return document block domain objects.
        return [DocumentBlockMondayObject.model_validate(block).map() for block in data]


# ** event: update_doc_block
class UpdateDocBlock(MondayEvent):
    '''
    Event to update the content of a doc block.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the UpdateDocBlock event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, block_id: str, content: Any, **kwargs) -> DocumentBlock:
        '''
        Update the content of a doc block.

        :param block_id: The block ID.
        :type block_id: str
        :param content: The new block content, as a dict, list, or pre-serialized JSON string.
        :type content: Any
        :return: The updated document block.
        :rtype: DocumentBlock
        '''

        # Update the block via the service.
        data = self.doc_service.update_doc_block(block_id=block_id, content=content)

        # Return the document block domain object.
        return DocumentBlockMondayObject.model_validate(data).map()


# ** event: delete_doc_block
class DeleteDocBlock(MondayEvent):
    '''
    Event to delete a doc block.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the DeleteDocBlock event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, block_id: str, **kwargs) -> Dict[str, Any]:
        '''
        Delete a doc block.

        :param block_id: The block ID.
        :type block_id: str
        :return: The deleted document block data (id).
        :rtype: Dict[str, Any]
        '''

        # Delete the block via the service and return the id payload.
        return self.doc_service.delete_doc_block(block_id=block_id)


# ** event: delete_doc_blocks
class DeleteDocBlocks(MondayEvent):
    '''
    Event to delete multiple doc blocks.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the DeleteDocBlocks event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, block_ids: List[str], **kwargs) -> List[Dict[str, Any]]:
        '''
        Delete multiple doc blocks.

        :param block_ids: The block IDs to delete.
        :type block_ids: List[str]
        :return: List of deleted document block data dicts (id).
        :rtype: List[Dict[str, Any]]
        '''

        # Delete the blocks via the service and return the id payloads.
        return self.doc_service.delete_doc_blocks(block_ids=block_ids)


# *** events: markdown and html interop

# ** event: export_markdown_from_doc
class ExportMarkdownFromDoc(MondayEvent):
    '''
    Event to export doc content as markdown.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the ExportMarkdownFromDoc event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, block_ids: List[str] = None, **kwargs) -> ExportMarkdownResult:
        '''
        Export doc content as markdown.

        :param doc_id: The document ID.
        :type doc_id: str
        :param block_ids: Optional block IDs to export. Exports the whole doc when omitted.
        :type block_ids: List[str]
        :return: The export markdown result.
        :rtype: ExportMarkdownResult
        '''

        # Export the markdown via the service.
        data = self.doc_service.export_markdown_from_doc(doc_id=doc_id, block_ids=block_ids)

        # Return the export markdown result domain object.
        return ExportMarkdownResultMondayObject.model_validate(data).map()


# ** event: add_content_to_doc_from_markdown
class AddContentToDocFromMarkdown(MondayEvent):
    '''
    Event to add markdown content to a doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the AddContentToDocFromMarkdown event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self, doc_id: str, markdown: str, after_block_id: str = None, **kwargs) -> DocBlocksFromMarkdownResult:
        '''
        Add markdown content to a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param markdown: The markdown content to add.
        :type markdown: str
        :param after_block_id: Optional block ID to insert the new content after.
        :type after_block_id: str
        :return: The doc blocks from markdown result.
        :rtype: DocBlocksFromMarkdownResult
        '''

        # Add the markdown content via the service.
        data = self.doc_service.add_content_to_doc_from_markdown(
            doc_id=doc_id,
            markdown=markdown,
            after_block_id=after_block_id,
        )

        # Return the doc blocks from markdown result domain object.
        return DocBlocksFromMarkdownResultMondayObject.model_validate(data).map()


# ** event: import_doc_from_html
class ImportDocFromHtml(MondayEvent):
    '''
    Event to import an HTML document as a new doc.
    '''

    # * attribute: doc_service
    doc_service: DocService

    # * init
    def __init__(self, doc_service: DocService):
        '''
        Initialize the ImportDocFromHtml event.

        :param doc_service: The doc service.
        :type doc_service: DocService
        '''

        # Set the doc service dependency.
        self.doc_service = doc_service

    # * method: execute
    def execute(self,
                workspace_id: str,
                html: str,
                kind: str = None,
                folder_id: str = None,
                title: str = None,
                **kwargs) -> ImportDocFromHtmlResult:
        '''
        Import an HTML document as a new doc in a workspace.

        :param workspace_id: The destination workspace ID.
        :type workspace_id: str
        :param html: The HTML content to import.
        :type html: str
        :param kind: Optional doc kind (public / private / share).
        :type kind: str
        :param folder_id: Optional destination folder ID.
        :type folder_id: str
        :param title: Optional title for the new doc.
        :type title: str
        :return: The import doc from HTML result.
        :rtype: ImportDocFromHtmlResult
        '''

        # Import the HTML document via the service.
        data = self.doc_service.import_doc_from_html(
            workspace_id=workspace_id,
            html=html,
            kind=kind,
            folder_id=folder_id,
            title=title,
        )

        # Return the import doc from HTML result domain object.
        return ImportDocFromHtmlResultMondayObject.model_validate(data).map()
