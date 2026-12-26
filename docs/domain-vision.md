# Domain Vision Statement - Tiferet Monday

**Status:** Draft - **Domain:** monday.com Work Management
**Companion:** docs/core-domain-distillation.md

## The bet: monday.com work reached as domain objects, not as hand-written API calls

Most programs that work with monday.com talk to its API directly. Each one writes its own queries, picks its own fields, and decides for itself what a board, an item, or a column value looks like once it comes back. A status value, a people value, and a file value all arrive as loosely shaped data, and every caller has to know how to read each kind. When the API changes a field or a version, every program that wrote its own queries has to find and fix its own copy. Nobody can say, without reading all of that code, what the program believes a board is.

Tiferet Monday takes the opposite bet. The things monday.com keeps, such as workspaces, boards, groups, columns, items, updates, docs, files, and people, are read and changed as domain objects with a settled shape. Each kind of column value comes back as the kind it is. Every change goes through one named operation, and every request speaks to the API in the same way, with the same version, the same handling of limits, and the same reporting of failures. The caller works with boards and items. The translation to and from the API is the domain's job.

## What this domain makes real

**Tiferet Monday is a client domain, built on the Tiferet framework, in which the work kept in a monday.com account is read and changed as domain objects.** A feature counts as implemented only when it is part of a release candidate, and anything that is not part of a release candidate belongs to build and prototype, the general bucket for **intended** features. No release candidate of Tiferet Monday exists yet, so everything this domain does is **intended**. It reads and creates boards, reads a board's columns, groups, and a first page of its items, creates items and subitems, reads and changes column values by kind, archives items, reads and adds updates on an item, and reads users, teams, the account, workspaces, and tags. It creates and deletes webhooks, and sends notifications. The same domain also manages the life of boards, groups, and columns, including typed status and dropdown columns, required columns, board dependencies, automations, and exports; reads board items page by page with a cursor and by column values; duplicates, moves, positions, and deletes items, including in bulk; works with item descriptions and item dependencies; uploads and links files; manages docs and their blocks, including markdown and HTML exchange; edits, likes, pins, and deletes updates; updates workspaces and manages folders; lists webhooks; reads API complexity, versions, and background job status; summarizes and looks back at board history; and searches across items, boards, docs, updates, users, and workspaces.

## What we get for it

### One shape for every kind of column value

A column value is handed back as the kind of value its column holds: a status with its label index, a number, a date, a set of people, a list of linked items, and so on. A caller reads the value it needs instead of unpacking raw data, and a kind the domain does not model still comes back as a plain column value rather than being lost.

### Work managed through named operations

Each change is one named operation, such as creating an item, changing a column value, or archiving an item. The same style covers the full life of boards, groups, columns, items, docs, updates, files, workspaces, and folders, so a script or an application manages monday.com work the same way everywhere.

### Large boards read steadily

Items are read page by page with a cursor, lazily one item at a time when wanted, and narrowed by a filter or by column values, so a large board never has to be read all at once.

### Content that moves in and out

Files are uploaded to item columns and updates, and existing files, outside links, and docs are linked into a file column. Docs are exported as markdown, extended with markdown, imported from HTML, and an item's description is set from markdown.

### Limits and versions handled in one place

Every request goes through one path to the API. When the API reports that its complexity budget is used up, the request is retried within a fixed number of attempts. Every request names API version 2026-10 unless the caller chooses another, and the complexity budget, the version in use, and the available versions can be read.

### Finding and looking back

Items, boards, docs, updates, users, and workspaces are found by search, each result carrying what the search index holds and, when it can be resolved, the live object. Board items are summarized, and item values and summaries are read as they stood at earlier times.

## The core of the work

The domain follows one path:

> **Reach** a workspace, board, item, doc, or person -> **read** it as domain objects, with column values by kind -> **change** it through one named operation -> **read** the result back.

One idea holds the rest together: the board is the home of work. Groups divide a board, columns define what each item records, and items carry the values. Updates, files, docs, dependencies, and history attach to items and boards. Workspaces and folders organize boards and docs. What varies from account to account is the boards, columns, and labels a team sets up. What varies from caller to caller is how much is read and by which filter. The objects, the typing of column values, and the path to the API are built once and work the same way everywhere.

## What it deliberately does not do

It does not replace monday.com. monday.com keeps the data, enforces its own permissions, runs automations, and decides what each API version offers. Tiferet Monday reads and changes that work through the API; it does not store a copy of it.

It does not receive webhook calls. It creates, lists, and deletes webhook subscriptions, but answering the calls monday.com sends is the job of the application that owns the callback address.

It does not manage who belongs to a workspace or a team. Workspace and team membership is intentionally deferred.

It does not provide its own framework. Domain objects, events, service contracts, and error handling follow the Tiferet framework. This domain supplies only the monday.com objects, operations, and API translation on top.

It does not present work on screen or decide what the work means. Which boards matter, and what a status or a date means to a team, belong to the application that uses this domain.
