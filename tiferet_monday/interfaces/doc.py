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

    # * method: create_doc_block
    @abstractmethod
    def create_doc_block(self,
                         doc_id: str,
                         block_type: str,
                         content: Any,
                         after_block_id: str = None,
                         parent_block_id: str = None) -> dict:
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
        :return: The created document block data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: create_doc_blocks
    @abstractmethod
    def create_doc_blocks(self, doc_id: str, blocks_input: List[dict], after_block_id: str = None) -> List[dict]:
        '''
        Create multiple content blocks in a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param blocks_input: The CreateBlockInput entries.
        :type blocks_input: List[dict]
        :param after_block_id: Optional block ID to insert the new blocks after.
        :type after_block_id: str
        :return: List of created document block data dicts.
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: update_doc_block
    @abstractmethod
    def update_doc_block(self, block_id: str, content: Any) -> dict:
        '''
        Update the content of a doc block.

        :param block_id: The block ID.
        :type block_id: str
        :param content: The new block content, as a dict, list, or pre-serialized JSON string.
        :type content: Any
        :return: The updated document block data.
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_doc_block
    @abstractmethod
    def delete_doc_block(self, block_id: str) -> dict:
        '''
        Delete a doc block.

        :param block_id: The block ID.
        :type block_id: str
        :return: The deleted document block data (id).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: delete_doc_blocks
    @abstractmethod
    def delete_doc_blocks(self, block_ids: List[str]) -> List[dict]:
        '''
        Delete multiple doc blocks.

        :param block_ids: The block IDs to delete.
        :type block_ids: List[str]
        :return: List of deleted document block data dicts (id).
        :rtype: List[dict]
        '''
        raise NotImplementedError()

    # * method: export_markdown_from_doc
    @abstractmethod
    def export_markdown_from_doc(self, doc_id: str, block_ids: List[str] = None) -> dict:
        '''
        Export doc content as markdown.

        :param doc_id: The document ID.
        :type doc_id: str
        :param block_ids: Optional block IDs to export. Exports the whole doc when omitted.
        :type block_ids: List[str]
        :return: The export markdown result data (success, markdown, error).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: add_content_to_doc_from_markdown
    @abstractmethod
    def add_content_to_doc_from_markdown(self, doc_id: str, markdown: str, after_block_id: str = None) -> dict:
        '''
        Add markdown content to a doc.

        :param doc_id: The document ID.
        :type doc_id: str
        :param markdown: The markdown content to add.
        :type markdown: str
        :param after_block_id: Optional block ID to insert the new content after.
        :type after_block_id: str
        :return: The doc blocks from markdown result data (success, block_ids, error).
        :rtype: dict
        '''
        raise NotImplementedError()

    # * method: import_doc_from_html
    @abstractmethod
    def import_doc_from_html(self,
                             workspace_id: str,
                             html: str,
                             kind: str = None,
                             folder_id: str = None,
                             title: str = None) -> dict:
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
        :return: The import doc from HTML result data (success, doc_id, error).
        :rtype: dict
        '''
        raise NotImplementedError()
