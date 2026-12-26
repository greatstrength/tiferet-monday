"""Tiferet Monday Doc Mappers"""

# *** imports

# ** core
from typing import List, Optional

# ** infra
from pydantic import Field

# ** app
from .core import MondayObject
from .user import UserMondayObject
from .workspace import WorkspaceMondayObject
from ..domain.doc import (
    DocumentBlock,
    Document,
    ExportMarkdownResult,
    DocBlocksFromMarkdownResult,
    ImportDocFromHtmlResult,
)

# *** mappers

# ** mapper: document_block_monday_object
class DocumentBlockMondayObject(DocumentBlock, MondayObject):
    '''
    MondayObject for document block payloads.
    '''

    # * attribute: created_by
    created_by: Optional[UserMondayObject] = Field(
        default=None,
        description='The user who created the block.'
    )

# ** mapper: document_monday_object
class DocumentMondayObject(Document, MondayObject):
    '''
    MondayObject for document payloads.
    '''

    # * attribute: created_by
    created_by: Optional[UserMondayObject] = Field(
        default=None,
        description='The user who created the document.'
    )

    # * attribute: workspace
    workspace: Optional[WorkspaceMondayObject] = Field(
        default=None,
        description='The workspace containing the document.'
    )

    # * attribute: blocks
    blocks: Optional[List[DocumentBlockMondayObject]] = Field(
        default=None,
        description='The content blocks of the document, when requested.'
    )

# ** mapper: export_markdown_result_monday_object
class ExportMarkdownResultMondayObject(ExportMarkdownResult, MondayObject):
    '''
    MondayObject for export markdown result payloads.
    '''

    pass

# ** mapper: doc_blocks_from_markdown_result_monday_object
class DocBlocksFromMarkdownResultMondayObject(DocBlocksFromMarkdownResult, MondayObject):
    '''
    MondayObject for doc blocks from markdown result payloads.
    '''

    pass

# ** mapper: import_doc_from_html_result_monday_object
class ImportDocFromHtmlResultMondayObject(ImportDocFromHtmlResult, MondayObject):
    '''
    MondayObject for import doc from html result payloads.
    '''

    pass
