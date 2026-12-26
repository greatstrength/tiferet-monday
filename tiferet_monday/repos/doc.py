"""Tiferet Monday Doc Repos"""

# *** imports

# ** core
import json
from typing import Any, List, Optional

# ** app
from .settings import MondayApiV2Repository
from ..interfaces.doc import DocService


# *** constants

# ** constant: document_fields
DOCUMENT_FIELDS = """
    id
    object_id
    name
    doc_kind
    workspace_id
    doc_folder_id
    url
    relative_url
    settings
    created_at
    updated_at
    created_by {
        id
        name
    }
    workspace {
        id
        name
    }
"""

# ** constant: document_block_fields
DOCUMENT_BLOCK_FIELDS = """
    id
    doc_id
    parent_block_id
    type
    content
    position
    created_at
    updated_at
    created_by {
        id
        name
    }
"""


# *** helpers

# ** helper: parse_json_scalar
def parse_json_scalar(value: Any) -> Any:
    '''
    Parse a Monday JSON scalar.
    Monday may return the scalar as an encoded JSON string or as an already-decoded object.

    :param value: The raw JSON scalar.
    :type value: Any
    :return: The parsed value.
    :rtype: Any
    '''

    # Decode encoded JSON strings.
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    # Return already-decoded values.
    return value

# ** helper: serialize_json
def serialize_json(value: Any) -> Any:
    '''
    Serialize a JSON argument for a Monday JSON variable.
    Serializes dict or list values with json.dumps; passes strings and None through unchanged.

    :param value: The JSON value, as a dict, list, or pre-serialized JSON string.
    :type value: Any
    :return: The serialized JSON value.
    :rtype: Any
    '''

    # Pass strings and None through unchanged.
    if value is None or isinstance(value, str):
        return value

    # Serialize structured values to a JSON string.
    return json.dumps(value)


# *** repos

# ** repo: doc_v2_repository
class DocV2Repository(DocService, MondayApiV2Repository):
    '''
    Concrete DocService implementation using the Monday.com GraphQL API.
    '''

    # * init
    def __init__(self, monday_api_key: str):
        '''
        Initialize the doc repository.

        :param monday_api_key: The Monday.com API key.
        :type monday_api_key: str
        '''

        # Initialize the parent repository.
        MondayApiV2Repository.__init__(self, monday_api_key)

    # * method: query_docs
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

        # Build variables and dynamic declarations for the provided arguments.
        variables = {}
        decls = []
        args = []
        if ids is not None:
            variables['ids'] = [int(i) for i in ids]
            decls.append('$ids: [ID!]')
            args.append('ids: $ids')
        if object_ids is not None:
            variables['objectIds'] = [int(i) for i in object_ids]
            decls.append('$objectIds: [ID!]')
            args.append('object_ids: $objectIds')
        if workspace_ids is not None:
            variables['workspaceIds'] = [int(i) for i in workspace_ids]
            decls.append('$workspaceIds: [ID]')
            args.append('workspace_ids: $workspaceIds')
        if limit is not None:
            variables['limit'] = limit
            decls.append('$limit: Int')
            args.append('limit: $limit')
        if page is not None:
            variables['page'] = page
            decls.append('$page: Int')
            args.append('page: $page')
        if order_by is not None:
            variables['orderBy'] = order_by
            decls.append('$orderBy: DocsOrderBy')
            args.append('order_by: $orderBy')
        decl = f" ({', '.join(decls)})" if decls else ''
        doc_args = f" ({', '.join(args)})" if args else ''

        # Execute the query.
        return self.execute_query(
            query=f"""
                query{decl} {{
                    docs{doc_args} {{
                        {DOCUMENT_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [doc for doc in (data.get('docs') or []) if doc],
        )

    # * method: query_doc_blocks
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

        # Build variables and dynamic declarations for optional pagination.
        variables = {'ids': [int(doc_id)]}
        decls = ['$ids: [ID!]']
        args = []
        if limit is not None:
            variables['limit'] = limit
            decls.append('$limit: Int')
            args.append('limit: $limit')
        if page is not None:
            variables['page'] = page
            decls.append('$page: Int')
            args.append('page: $page')
        block_args = f" ({', '.join(args)})" if args else ''

        # Navigate to the first doc's blocks, tolerating a missing doc.
        def _doc_blocks(data):
            docs = data.get('docs') or []
            if not docs or not docs[0]:
                return []
            return [block for block in (docs[0].get('blocks') or []) if block]

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ({', '.join(decls)}) {{
                    docs (ids: $ids) {{
                        id
                        blocks{block_args} {{
                            {DOCUMENT_BLOCK_FIELDS}
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=_doc_blocks,
        )

    # * method: create_doc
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

        # Build variables, omitting doc owners when unset.
        variables = {'location': location}
        decl = ''
        arg = ''
        if doc_owner_ids is not None:
            variables['docOwnerIds'] = [int(i) for i in doc_owner_ids]
            decl = ', $docOwnerIds: [ID!]'
            arg = ', doc_owner_ids: $docOwnerIds'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($location: CreateDocInput!{decl}) {{
                    create_doc (location: $location{arg}) {{
                        {DOCUMENT_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_doc') or {},
        )

    # * method: update_doc_name
    def update_doc_name(self, doc_id: str, name: str) -> Any:
        '''
        Update a doc name.
        update_doc_name returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :param name: The new document name.
        :type name: str
        :return: The parsed update_doc_name JSON payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($docId: ID!, $name: String!) {
                    update_doc_name (docId: $docId, name: $name)
                }
            """,
            variables={'docId': int(doc_id), 'name': name},
            start_node=lambda data: parse_json_scalar(data.get('update_doc_name')),
        )

    # * method: duplicate_doc
    def duplicate_doc(self, doc_id: str, duplicate_type: str = None) -> Any:
        '''
        Duplicate a doc.
        duplicate_doc returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :param duplicate_type: Optional duplication type (duplicate_doc_with_content / duplicate_doc_with_content_and_updates).
        :type duplicate_type: str
        :return: The parsed duplicate_doc JSON payload.
        :rtype: Any
        '''

        # Build variables, omitting the duplication type when unset.
        variables = {'docId': int(doc_id)}
        decl = ''
        arg = ''
        if duplicate_type is not None:
            variables['duplicateType'] = duplicate_type
            decl = ', $duplicateType: DuplicateType'
            arg = ', duplicateType: $duplicateType'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($docId: ID!{decl}) {{
                    duplicate_doc (docId: $docId{arg})
                }}
            """,
            variables=variables,
            start_node=lambda data: parse_json_scalar(data.get('duplicate_doc')),
        )

    # * method: delete_doc
    def delete_doc(self, doc_id: str) -> Any:
        '''
        Delete a doc.
        delete_doc returns a JSON scalar, so no selection set is requested.

        :param doc_id: The document ID.
        :type doc_id: str
        :return: The parsed delete_doc JSON payload.
        :rtype: Any
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($docId: ID!) {
                    delete_doc (docId: $docId)
                }
            """,
            variables={'docId': int(doc_id)},
            start_node=lambda data: parse_json_scalar(data.get('delete_doc')),
        )

    # * method: create_doc_block
    def create_doc_block(self,
                         doc_id: str,
                         block_type: str,
                         content: Any,
                         after_block_id: str = None,
                         parent_block_id: str = None) -> dict:
        '''
        Create a content block in a doc.
        Serializes dict or list content with json.dumps; passes strings through unchanged.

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

        # Build variables, omitting unset optional arguments.
        variables = {
            'docId': int(doc_id),
            'type': block_type,
            'content': serialize_json(content),
        }
        decls = []
        args = []
        if after_block_id is not None:
            variables['afterBlockId'] = after_block_id
            decls.append('$afterBlockId: String')
            args.append('after_block_id: $afterBlockId')
        if parent_block_id is not None:
            variables['parentBlockId'] = parent_block_id
            decls.append('$parentBlockId: String')
            args.append('parent_block_id: $parentBlockId')
        decl = ''.join(', ' + d for d in decls)
        arg = ''.join(', ' + a for a in args)

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($docId: ID!, $type: DocBlockContentType!, $content: JSON!{decl}) {{
                    create_doc_block (doc_id: $docId, type: $type, content: $content{arg}) {{
                        {DOCUMENT_BLOCK_FIELDS}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('create_doc_block') or {},
        )

    # * method: create_doc_blocks
    def create_doc_blocks(self, doc_id: str, blocks_input: List[dict], after_block_id: str = None) -> List[dict]:
        '''
        Create multiple content blocks in a doc.
        create_doc_blocks returns DocumentBlockV2, whose content is a BlockContent union list,
        so the block metadata fields are selected without content.

        :param doc_id: The document ID.
        :type doc_id: str
        :param blocks_input: The CreateBlockInput entries.
        :type blocks_input: List[dict]
        :param after_block_id: Optional block ID to insert the new blocks after.
        :type after_block_id: str
        :return: List of created document block data dicts.
        :rtype: List[dict]
        '''

        # Build variables, omitting after_block_id when unset.
        variables = {
            'docId': int(doc_id),
            'blocksInput': list(blocks_input),
        }
        decl = ''
        arg = ''
        if after_block_id is not None:
            variables['afterBlockId'] = after_block_id
            decl = ', $afterBlockId: String'
            arg = ', afterBlockId: $afterBlockId'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($docId: ID!, $blocksInput: [CreateBlockInput!]!{decl}) {{
                    create_doc_blocks (docId: $docId, blocksInput: $blocksInput{arg}) {{
                        id
                        doc_id
                        parent_block_id
                        type
                        position
                        created_at
                        updated_at
                        created_by {{
                            id
                            name
                        }}
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: [block for block in (data.get('create_doc_blocks') or []) if block],
        )

    # * method: update_doc_block
    def update_doc_block(self, block_id: str, content: Any) -> dict:
        '''
        Update the content of a doc block.
        Serializes dict or list content with json.dumps; passes strings through unchanged.

        :param block_id: The block ID.
        :type block_id: str
        :param content: The new block content, as a dict, list, or pre-serialized JSON string.
        :type content: Any
        :return: The updated document block data.
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($blockId: String!, $content: JSON!) {{
                    update_doc_block (block_id: $blockId, content: $content) {{
                        {DOCUMENT_BLOCK_FIELDS}
                    }}
                }}
            """,
            variables={'blockId': block_id, 'content': serialize_json(content)},
            start_node=lambda data: data.get('update_doc_block') or {},
        )

    # * method: delete_doc_block
    def delete_doc_block(self, block_id: str) -> dict:
        '''
        Delete a doc block.

        :param block_id: The block ID.
        :type block_id: str
        :return: The deleted document block data (id).
        :rtype: dict
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($blockId: String!) {
                    delete_doc_block (block_id: $blockId) {
                        id
                    }
                }
            """,
            variables={'blockId': block_id},
            start_node=lambda data: data.get('delete_doc_block') or {},
        )

    # * method: delete_doc_blocks
    def delete_doc_blocks(self, block_ids: List[str]) -> List[dict]:
        '''
        Delete multiple doc blocks.

        :param block_ids: The block IDs to delete.
        :type block_ids: List[str]
        :return: List of deleted document block data dicts (id).
        :rtype: List[dict]
        '''

        # Execute the mutation.
        return self.execute_query(
            query="""
                mutation ($blockIds: [ID!]!) {
                    delete_doc_blocks (block_ids: $blockIds) {
                        id
                    }
                }
            """,
            variables={'blockIds': list(block_ids)},
            start_node=lambda data: [block for block in (data.get('delete_doc_blocks') or []) if block],
        )

    # * method: export_markdown_from_doc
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

        # Build variables, omitting block IDs when unset.
        variables = {'docId': int(doc_id)}
        decl = ''
        arg = ''
        if block_ids is not None:
            variables['blockIds'] = list(block_ids)
            decl = ', $blockIds: [String!]'
            arg = ', blockIds: $blockIds'

        # Execute the query.
        return self.execute_query(
            query=f"""
                query ($docId: ID!{decl}) {{
                    export_markdown_from_doc (docId: $docId{arg}) {{
                        success
                        markdown
                        error
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('export_markdown_from_doc') or {},
        )

    # * method: add_content_to_doc_from_markdown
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

        # Build variables, omitting after_block_id when unset.
        variables = {'docId': int(doc_id), 'markdown': markdown}
        decl = ''
        arg = ''
        if after_block_id is not None:
            variables['afterBlockId'] = after_block_id
            decl = ', $afterBlockId: String'
            arg = ', afterBlockId: $afterBlockId'

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($docId: ID!, $markdown: String!{decl}) {{
                    add_content_to_doc_from_markdown (docId: $docId, markdown: $markdown{arg}) {{
                        success
                        block_ids
                        error
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('add_content_to_doc_from_markdown') or {},
        )

    # * method: import_doc_from_html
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

        # Build variables, omitting unset optional arguments.
        variables = {'workspaceId': int(workspace_id), 'html': html}
        decls = []
        args = []
        if kind is not None:
            variables['kind'] = kind
            decls.append('$kind: DocKind')
            args.append('kind: $kind')
        if folder_id is not None:
            variables['folderId'] = int(folder_id)
            decls.append('$folderId: ID')
            args.append('folderId: $folderId')
        if title is not None:
            variables['title'] = title
            decls.append('$title: String')
            args.append('title: $title')
        decl = ''.join(', ' + d for d in decls)
        arg = ''.join(', ' + a for a in args)

        # Execute the mutation.
        return self.execute_query(
            query=f"""
                mutation ($workspaceId: ID!, $html: String!{decl}) {{
                    import_doc_from_html (workspaceId: $workspaceId, html: $html{arg}) {{
                        success
                        doc_id
                        error
                    }}
                }}
            """,
            variables=variables,
            start_node=lambda data: data.get('import_doc_from_html') or {},
        )
