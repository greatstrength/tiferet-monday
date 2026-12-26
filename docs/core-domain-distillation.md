# Core Domain Distillation - Tiferet Monday

**Status:** Draft - **Domain:** monday.com Work Management
**Companion:** docs/domain-vision.md

## 1. Purpose of this document

The vision statement says what Tiferet Monday is for. This document says how the domain works: its vocabulary, its behaviors, the rules those behaviors keep, and how the parts relate to each other. It is written for the people who know the domain: the teams that run their work in monday.com, and the developers who build applications on top of it. Read it before you propose a change to how boards, items, columns, docs, updates, or search behave.

Sections of this document are numbered so that other documents can cite a specific claim by its number. This document never cites those other documents back.

This document describes the prototype line of Tiferet Monday together with every feature implemented on its build line. Parts marked **intended** are implemented on the build line and do not yet exist on the prototype line. Every behavior here describes the domain as it works today on the prototype line unless it is marked **intended**. The behaviors marked intended are: naming API version 2026-10 on every request, cursor pagination of board items, and the multipart file transport (5.1); listing boards, and the life of boards, groups, and columns, including column revisions and settings, typed status and dropdown columns, required columns, board dependencies, automations, and exports (5.2); filtered and cursor-paged item reads, item duplication, movement, and position, clearing updates, JSON column values, label creation, bulk archive and delete, item descriptions, and item dependencies (5.3); files and assets (5.4); docs and their blocks (5.5); richer update queries, editing, reactions, and pinning (5.6); updating and deleting workspaces, the workspace context, and folders (5.7); listing webhooks and giving a webhook configuration as a dictionary (5.8); user photo addresses, kind, and status (5.9); search across entities (5.10); and API complexity, versions, the enriched account, background job status, and board analytics and history (5.11). Workspace and team membership is intentionally deferred and is not marked intended.

## 2. The core domain, restated precisely

The core domain of Tiferet Monday is **reading and changing the work kept in a monday.com account as domain objects, so that boards, items, column values, docs, updates, files, and people are handled in one settled shape through named operations**.

It has one shape:

> **Reach** - **Read** - **Change** - **Read back**

A caller reaches a workspace, board, item, doc, or person by its identity. It reads that thing as a domain object, with each column value as the kind it is. It changes it through one named operation. It reads the result back as a domain object. Throughout, the board is the home of work: groups divide it, columns define what items record, and items carry the values.

The domain has four axes of variation:

1. **Kind of thing** - workspaces and folders, boards, groups, columns, items and subitems, updates, docs, files, users, teams, tags, and webhooks. Each kind has its own objects and operations, and all of them share one path to the API.
2. **Kind of column** - the kind of value a column holds, such as status, people, numbers, date, dropdown, file, or doc. The domain models the common kinds and hands back any other kind as a plain column value.
3. **Lens of reading** - one object by identity, a list, a page by cursor, a filter by column values or query rules, a summary, a history, or a search.
4. **API version** - the version of the monday.com API a request speaks. Today requests name a version only when the caller gives one. **Intended:** every request names version 2026-10 unless the caller chooses another.

Everything else, such as turning API answers into domain objects, typing column values, retrying when the complexity budget is used up, and reporting API failures, is the same job whatever the kind, column, lens, or version.

## 3. Ubiquitous language

**Account** - the monday.com account the API key belongs to. It has a name, a slug, a tier, and a country. **Intended:** it also carries its member count, creation date, first day of the week, sign-up product, trial state, plan, and products.

**Account plan** - **intended:** the plan of an account: its maximum users, period, tier, and version.

**Account product** - **intended:** one product an account uses, with its kind, tier, and default workspace.

**Workspace** - a named place that holds boards, docs, and folders. A workspace is open or closed, and active, archived, or deleted. **Intended:** a workspace also says whether it is the default workspace.

**Folder** - **intended:** a named place inside a workspace that holds boards and other folders. A folder may sit inside a parent folder, and it carries a color, an icon, and a font weight.

**Board** - the home of work: a named table of items, divided into groups and described by columns. A board is public, private, or shareable, and active, archived, or deleted. It belongs to a workspace.

**Group** - a named, colored division of a board that holds items, with a position on the board.

**Column** - a named slot of one kind on every item of a board. A column has a title, a kind, a description, and settings. **Intended:** a column also carries its settings as an object and a revision, which is used to keep two changes from overwriting each other.

**Column kind** - what a column records, such as status, text, numbers, people, date, dropdown, file, doc, dependency, or timeline.

**Column value** - the value one item holds in one column. Every column value has the column's identity, title, kind, a text form, and a raw form. A typed column value adds the fields of its kind, such as the label index of a status or the number of a numbers column.

**Item** - one row of a board. An item has a name, belongs to one board and one group, and is active, archived, or deleted. It records who created it and when it was created and last changed.

**Subitem** - an item that belongs to a parent item.

**Item page** - **intended:** one page of a board's items, with the cursor for the next page, and a way to tell whether more pages follow.

**Bulk item operation result** - **intended:** the answer to a bulk archive or bulk delete of items, carrying the identity of the background job that carries it out.

**Dependency edge** - **intended:** one predecessor relationship of an item: the predecessor item, the kind of relationship (finish to start, start to start, finish to finish, or start to finish), and a lag in days, which may be negative.

**Item dependency** - **intended:** one item together with all of its predecessor edges.

**Update** - a comment on an item, with its body in HTML and in plain text, its creator, and its replies. **Intended:** an update also carries when it was created, changed, and edited, its reactions, and where it is pinned to the top.

**Reply** - a response to an update.

**Like** - **intended:** a reaction on an update, with its creator, reaction type, and dates.

**Update pin** - **intended:** the record that an update is pinned to the top of an item.

**Asset** - **intended:** a file kept in monday.com, with its name, addresses, extension, size, creation date, image dimensions, and the user who uploaded it.

**File input** - **intended:** one entry that links an existing asset, an outside file address, or a doc into a file column, with a display name and the kind of source.

**Document** - **intended:** a monday.com doc: a named piece of writing in a workspace or folder, public, private, or shareable, made of content blocks. A doc has a document identity used in every operation, and a separate object identity that appears in its address.

**Document block** - **intended:** one content block of a doc, with its kind, content, position, parent block when nested, and creator.

**Webhook** - a subscription that asks monday.com to call an address when an event happens on a board.

**Tag** - a shared label, with a name and a color, used by tags columns.

**User** - a person in the account, with a name, email, title, and flags such as admin, guest, and enabled. **Intended:** a user also carries a photo address with several sizes, a kind, and a status.

**Photo address** - **intended:** the addresses of a user's photo in several sizes: original, small, thumb, thumb small, and tiny.

**Team** - a named group of users, with a picture.

**Notification** - a message sent to a user about a board or an item.

**Complexity** - **intended:** the API complexity budget of a request: what was available before, what remains after, the cost of the request, and the seconds until the budget resets.

**API version** - **intended:** one version of the monday.com API, with its value, display name, and kind, such as current, deprecated, or release candidate.

**Background job** - **intended:** work monday.com carries out after answering, such as a bulk archive, a bulk delete, or a board export. Its status is pending, running, completed, failed, expired, or cancelled, and a finished job carries totals of items processed, succeeded, and failed.

**Required columns** - **intended:** the columns a board requires, given as their identities.

**Board dependencies** - **intended:** a page of a board's items with their predecessor edges, and the total count across pages.

**Dependency column configuration** - **intended:** the configuration of a board's dependency columns, held per account, board, and user.

**Board automation** - **intended:** an automation on a board, with its creator, whether it is active, its title, description, workflow blocks and variables, importance, and template origin.

**Automations page** - **intended:** a page of board automations with a cursor for the next page, and the read-only automations set up in an older way.

**Board export** - **intended:** a file of a board's contents. An export either hands back a download address that expires, or starts a background job whose status is running, completed, failed, or cancelled.

**Aggregate result** - **intended:** the answer to a summary over board items: result sets of named entries, each entry a number or a grouping value.

**Items history** - **intended:** snapshots of items at chosen times, with a cursor for more, and, when results are partial, the earliest available date and why the range was limited.

**Aggregate history** - **intended:** summaries of board items at chosen times, with the boards that contributed to a merged result.

**Search result** - **intended:** one match from the monday.com search index, carrying the indexed data and, when it can be resolved, the live object. The live object is absent when the match is deleted, inaccessible, or not yet indexed.

**Context** - the caller-facing handle on one domain object, such as a board, an item, a user, and, **intended**, a doc or a workspace. A context exposes the object's facts and the operations that act on it.

**Application context** - the entry point a caller starts from, which reaches boards, items, users, workspaces, tags, and webhooks, and, **intended**, docs, files, folders, search, and API information.

## 4. What the domain reads and operates on

**The account's work.** The workspaces, folders, boards, groups, columns, items, updates, docs, files, users, teams, tags, and webhooks kept in monday.com. The domain reads them as domain objects and never keeps a copy of its own.

**The API key.** Every request is made with the caller's monday.com API key, and sees only what that key may see.

**The requests.** A read names a thing by identity, or asks for a list, a page, a filter, a summary, or a search. A change names one operation and its values. Column values are given in the form monday.com expects for the column's kind.

**The conventions that give the domain its leverage.** Every object is known by its monday.com identity. A column value is read by its column kind, so the same read works for every kind. Every request goes through one path to the API, which reports an API failure as one kind of failure and retries when the complexity budget is used up. A board or item that is not found is answered as absent rather than as a failure.

## 5. The behaviors

### 5.1 Reaching the API: versions, limits, failures, and transport

*Sending every request the same way.*

Every request is sent to the monday.com API with the caller's API key. An answer that reports errors is turned into one kind of API failure. When the API reports that the complexity budget is used up, the request is retried, up to a fixed number of attempts. Today a request names an API version only when the caller gives one, and the default version of 2025-01 is not sent. **Intended:** every request names API version 2026-10 unless the caller chooses another version.

Today a board's items are read as one limited first page. **Intended:** a board's items are read page by page with a cursor. A page carries its items and the cursor for the next page, and says whether more pages follow. A lazy reading walks the pages one item at a time, up to an optional maximum, so a large board is never held at once.

**Intended:** files are sent through the multipart file endpoint of the API, as a file path, raw bytes, or a binary stream.


**Agnostic or variable:** variable along the API version axis. The path, the failure reporting, and the retry are the same for every request.

### 5.2 Boards: boards, groups, and columns

*Reaching a board and shaping what it holds.*

Today a board is read by its identity, and a board that is not found is answered as absent. A board is created with a name, a kind, and optionally a workspace. A board's columns and groups are read. An item is created on a board, optionally in a group and with column values. Listing boards is not offered today. **Intended:** boards are listed, optionally by identity, with a limit and a page.

**Intended: boards.** A board is updated one attribute at a time, duplicated with a chosen duplication type and optionally a new name, workspace, folder, and subscribers, archived, or deleted.

**Intended: groups.** A group is created with a name, color, and position relative to another group. A group is updated one attribute at a time, duplicated, archived, or deleted.

**Intended: columns.** A column is created with a title, kind, description, defaults, position after another column, capabilities, and a chosen identity. A column's title or another metadata property is changed, and a column is deleted. A column is updated with its kind and its revision, changing its title, description, width, capabilities, or settings, so that a stale revision does not overwrite a newer change. The schema of a column kind is read. A status column and a dropdown column are created and updated with typed settings.

**Intended: required columns.** A column is added to, or removed from, the columns a board requires, optionally for one kind of entity. The answer is the board's required columns.

**Intended: board dependencies.** The items of a board are read with their predecessor edges, by limit and page, optionally including items without predecessors. The dependency column configuration of a board is read for an account and a user.

**Intended: automations.** Board automations are read as a page, optionally by automation identity or board identity, with a limit and a cursor. An automation is deleted from a board, and the answer says whether the deletion succeeded.

**Intended: exports.** A board export is created, optionally with export options and a time zone. The answer is either a download address with its expiry, or a background job identity. The status of an export job is read, with the download address when it completed, and the failure reason when it failed.

**Agnostic or variable:** variable along the kind of thing axis and the kind of column axis. The operations are the same for every board. The groups, columns, and column kinds differ for each board.

### 5.3 Items: reading, changing, and moving items

*Working with the rows of a board.*

Today items are read by their identities. An item's detail and its column values are read, optionally for chosen columns, and each column value comes back as its kind. One column value is changed. A subitem is created under an item. An item is archived. The updates of an item are read, and an update is added to it.

**Intended: reading.** A page of a board's items is read with a cursor, optionally narrowed by query rules, an operator, ordering, or identities. A page of items matching one or more column values is read with a cursor, and a lazy reading walks those pages one item at a time.

**Intended: changing.** An item is deleted, or moved to another group. Several column values are changed at once. A column value is changed with a full JSON value for its kind. Creating an item, creating a subitem, and changing column values may create missing labels when asked.

**Intended: life and position.** An item is duplicated, optionally with its updates. An item is moved to another board and group, optionally with a mapping of columns and subitem columns. An item's position is changed within its group or board, to the top of a group or relative to another item. An item's updates are cleared.

**Intended: bulk.** Items on a board are archived or deleted in bulk. The answer carries the identity of the background job, whose status is read as described in 5.11.

**Intended: description and dependencies.** An item's description is set from markdown, and the answer says whether it succeeded and which blocks were created. An item's dependency is read as the item with its predecessor edges. A dependency column value is updated on one item, optionally with a new date for the successor, or on several items of a board at once.

Reading the subitems of a parent item is prepared in the domain but is not offered to a caller on either line.

**Agnostic or variable:** variable along the lens of reading axis and the kind of column axis.

### 5.4 Files and assets (intended)

*Attaching files to items and updates, and reading them back.* **Intended.**

A file is uploaded to a file column on an item, or attached to an update, and the answer is the asset. Assets are read by their identities, for an item, optionally from a chosen source or chosen columns, and for an update. A file column on an item is updated by linking existing assets, outside file addresses, or docs, each given as a file input.

**Agnostic or variable:** agnostic.

### 5.5 Docs: documents and blocks (intended)

*Keeping and shaping monday.com docs.* **Intended.**

Docs are listed, optionally by document identity, object identity, or workspace, with a limit, page, and ordering. One doc is read by its identity. A doc is created in a workspace or on a board item column, optionally with owners. A doc is renamed, duplicated, or deleted. A doc's blocks are read, with a limit and page.

A block is created with a kind and content, optionally after another block or under a parent block. Several blocks are created at once. A block's content is changed. One block or several blocks are deleted.

A doc's content, or chosen blocks, is exported as markdown. Markdown is added to a doc, optionally after a block. An HTML document is imported as a new doc in a workspace, optionally in a folder, with a kind and title. Each of these answers says whether it succeeded, and carries the result or the error.

**Agnostic or variable:** agnostic.

### 5.6 Updates: comments, replies, reactions, and pins

*Talking about an item.*

Today the updates of an item are read with a limit, and an update is added to an item. A notification is sent to a user about a board or an item. An update can be deleted.

**Intended:** updates are read for an item, by update identities, or within a creation date range, with a limit and page. An update is created with a body, optionally as a reply to a parent update, with mentions, an original creation date, and the choice to post as the app. An update's body is edited, and an update is deleted. An update is liked, optionally with a reaction type, or unliked. An update is pinned to the top of an item, or unpinned. An update carries its reactions and pins when read.

**Agnostic or variable:** agnostic.

### 5.7 Workspaces and folders

*Organizing boards and docs.*

Today workspaces are listed, optionally by identity or kind, with a limit, and a workspace is created with a name, kind, and description. Listed and created workspaces come back as workspace objects. A workspace can be deleted.

**Intended:** workspaces are listed with further filters for state, ordering, membership kind, and query rules, and come back as workspace contexts. One workspace is read by identity. A workspace is created optionally for an account product. A workspace is updated with new attributes, and deleted. A workspace context exposes the workspace's facts and its update, delete, and folder operations.

**Intended: folders.** Folders are listed, optionally by workspace or folder identity, with a limit and page. A folder is created with a name, optionally in a workspace or parent folder, with a color, icon, and font weight. A folder is updated, including its parent, workspace, position, and account product, or deleted. A folder carries its workspace, parent, subfolders, and the boards it holds.

Managing who belongs to a workspace or a team is intentionally deferred.

**Agnostic or variable:** variable along the kind of thing axis.

### 5.8 Webhooks

*Subscribing to events on a board.*

Today a webhook is created on a board with an address, an event type, and optionally a configuration given as text, and a webhook is deleted.

**Intended:** the webhooks of a board are listed, optionally only those of the app. A webhook configuration may be given as a dictionary, which is sent as JSON, or as text. Listing, creating, and deleting webhooks are offered both from the application context and from the board context.

**Agnostic or variable:** agnostic.

### 5.9 Users, teams, and the account

*Knowing who is in the account.*

Today users are listed, optionally by identity, with a limit. The current user, the owner of the API key, is read. Teams are listed, optionally by identity. The account is read. A user context exposes the user's facts, including the original photo address, and the user's teams.

**Intended:** a user carries a photo address with several sizes, a kind, and a status, and the user context exposes them. The older original and thumb photo fields are filled from the photo address when they are not given. The account carries its member count, creation date, first day of the week, sign-up product, trial state, plan, and products.

**Agnostic or variable:** agnostic.

### 5.10 Search across entities (intended)

*Finding work by words.* **Intended.**

Items, boards, docs, updates, users, and workspaces are searched by a query. A search may set a limit, a strategy of speed, balance, or quality, and a window of creation and last-update times. Item, board, and update searches may be narrowed to boards and workspaces. Doc searches may be narrowed to workspaces or identities, and doc results may carry highlighted snippets of the name and content. Update searches may be narrowed to creators. Workspace searches may be narrowed to workspaces or a kind.

Each result carries the indexed data and, when it can be resolved, the live object.

**Agnostic or variable:** variable along the lens of reading axis.

### 5.11 API information, background jobs, analytics, and history (intended)

*Knowing the API's limits and versions, following background work, and looking back.* **Intended.**

The complexity budget of a request is read. The API version used by the request, and the available API versions, are read. The status of a background job is read, with its result totals when it has finished.

Board items are summarized by an aggregate query. Item snapshots are read at chosen times, and summaries of items are read at chosen times. From a board context, these queries are given the board as their source when the query does not name one.

**Agnostic or variable:** variable along the lens of reading axis.

### 5.12 Tags

*Sharing labels.*

Tags are listed, optionally by identity. A tag is created, or returned if it already exists, optionally for a board.

**Agnostic or variable:** agnostic.

## 6. How the behaviors compose

The behaviors form one path from reaching work to reading the result of a change:

```mermaid
flowchart LR
    A[Caller] --> P[Application context]
    P --> W[Workspace or folder]
    P --> B[Board context]
    W --> B
    B --> I[Item context]
    B --> G[Groups and columns]
    I --> V[Column values by kind]
    I --> U[Updates]
    I --> F[Files and assets]
    P --> D[Doc context]
    P --> S[Search]
    P --> M[API information and jobs]
```

Folders, files and assets, docs, search, API information and jobs, and the wider board and item operations are intended.

- **Reach.** The application context reaches a board, an item, a user, or a workspace, and hands back a context or a domain object.
- **Read.** A context reads the object's facts, and reads what it holds: a board's groups, columns, and items, an item's column values and updates.
- **Change.** A named operation changes one thing and reads the result back as a domain object or a context.
- **Follow.** Intended bulk operations and exports hand back a job identity, which is followed by reading the job status.

Two compositions matter most. Cursor pagination composes a page read with a lazy walk, so the same page read serves both a single page and a whole board. Search composes the index with the live objects, so a result can be used even when the live object is absent.

## 7. Relationships and cross-boundary rules

### 7.1 Containment

An account holds workspaces, users, and teams. A workspace holds boards, docs, and folders, and a folder holds boards, docs, and folders. A board holds groups, columns, and items. A group holds items. An item holds column values, updates, and subitems. An update holds replies, and, intended, reactions and pins. A doc holds blocks.

### 7.2 What attaches to a board and an item

Groups, columns, items, webhooks, and, intended, required columns, automations, dependencies, and exports attach to a board. Column values, updates, files, subitems, the description, and dependencies attach to an item. History and summaries are read over the items of a board.

### 7.3 Rules that keep references honest

- An item names the board and group it belongs to. A subitem names its parent item.
- A column value names its column, and is read by the column's kind.
- A webhook names its board.
- A doc has a document identity for operations, and an object identity for its address. The two are not interchangeable.
- A column update names the column's revision, so a stale change is refused. **Intended.**

### 7.4 What does not cross a boundary

Permissions are enforced by monday.com, not by this domain. A webhook call is received by the application that owns the callback address. Workspace and team membership is intentionally deferred.

## 8. The agnostic core and the variable edge

### 8.1 Built once

- The domain objects and their shared base, which ignores unknown fields and reads numbers as text where identities arrive as numbers.
- The typing of column values by column kind, with a plain column value for any kind not modeled.
- The one path to the API, with one kind of API failure and the retry on complexity budget exhaustion.
- The context pattern, in which a handle on one object exposes its facts and operations.

### 8.2 Varies per account and caller

- The workspaces, boards, groups, columns, and labels a team sets up.
- The column kinds a board uses.
- How much is read, and by which page, filter, summary, or search.
- The API version a request speaks.

### 8.3 Entanglements, honestly stated

- **Operations prepared but not offered, today.** The prototype prepares archiving a board, adding a column, creating a group, deleting an item, moving an item to a group, and changing several column values, but no caller can reach them. They are offered on the build line and are marked intended (5.2 and 5.3).
- **Subitems cannot be listed.** Reading the subitems of a parent item is prepared on both lines, but no caller can reach it.
- **The default API version is not sent, today.** The prototype names a default version of 2025-01 but sends a version only when the caller gives one. Sending 2026-10 by default is intended (5.1).
- **Two identities for a doc.** A doc's document identity and object identity are easy to confuse, and the domain keeps both (7.3).
- **Background work answered before it is done.** Bulk archive, bulk delete, and some exports answer with a job identity, so the caller must read the job status to know the outcome (5.3 and 5.11).
- **Search results without a live object.** A search result may carry indexed data with no live object when the match is deleted, inaccessible, or not yet indexed (5.10).

## 9. Boundaries

### 9.1 Inside the domain

- Workspaces, and, intended, folders.
- Boards, groups, and columns, and, intended, their full life, required columns, board dependencies, automations, and exports.
- Items, subitems, and column values by kind, and, intended, item pages, bulk operations, descriptions, and dependencies.
- Updates and replies, and, intended, reactions and pins.
- Intended: files and assets, docs and blocks, and search.
- Users, teams, the account, tags, notifications, and webhooks.
- Intended: API complexity, versions, background job status, analytics, and history.

### 9.2 Outside the domain

- **Keeping the data and enforcing permissions** - owned by monday.com.
- **Running automations** - owned by monday.com. This domain reads and deletes board automations.
- **Receiving webhook calls** - owned by the application that owns the callback address.
- **Workspace and team membership** - intentionally deferred.
- **Domain object, event, and service machinery** - owned by the Tiferet framework.
- **Showing work on screen** - owned by the application that uses this domain.

## 10. Where this leads

The directions already implemented on the build line are marked **intended** where they are described: API version 2026-10 by default, cursor pagination, and file transport (5.1); the life of boards, groups, and columns, typed columns, required columns, board dependencies, automations, and exports (5.2); item reads, life, bulk operations, descriptions, and dependencies (5.3); files and assets (5.4); docs (5.5); updates (5.6); workspaces and folders (5.7); webhooks (5.8); users and the account (5.9); search (5.10); and API information, jobs, analytics, and history (5.11). The items below are directions the analysis implies. None of them is agreed.

1. **Listing subitems** - offering the prepared read of a parent item's subitems to callers (5.3 and 8.3).
2. **Workspace and team membership** - managing who belongs to a workspace or a team, intentionally deferred for now (5.7 and 9.2).
3. **Bringing the build line to the prototype line** - carrying the intended behaviors onto the prototype line, so that intended becomes today.
