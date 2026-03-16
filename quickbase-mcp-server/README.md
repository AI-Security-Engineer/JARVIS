# QuickBase MCP Server

**Version:** 1.0.0
**Status:** Production Ready

---

## Overview

The QuickBase MCP Server provides Model Context Protocol (MCP) tools for interacting with QuickBase applications. It enables querying, navigating, updating, and responding to QuickBase data through a standardized MCP interface.

## Features

### Core Capabilities

1. **Query Records** - Query records from QuickBase tables using QuickBase query syntax
2. **Get Record** - Retrieve specific records by ID
3. **Create Record** - Create new records in QuickBase tables
4. **Update Record** - Update existing records
5. **Get Table Schema** - Retrieve table metadata and field definitions
6. **Parse URL** - Extract app/table/record IDs from QuickBase URLs

## Installation

### Prerequisites

- Node.js 18+ and npm
- TypeScript and tsx
- QuickBase User Token or App Token

### Setup

1. **Install dependencies:**
```bash
cd quickbase-mcp-server
npm install
```

2. **Configure QuickBase credentials:**

   Set environment variables or add to `~/.cursor/mcp.json`:
   ```json
   {
     "mcpServers": {
       "quickbase": {
         "command": "npx",
         "args": [
           "-y",
           "tsx",
           "/home/augustine/Cursor_Projects/JARVIS/quickbase-mcp-server/index.ts"
         ],
         "description": "QuickBase MCP Server",
         "env": {
           "QUICKBASE_REALM": "candescent",
           "QUICKBASE_USER_TOKEN": "your-user-token-here",
           "QUICKBASE_APP_TOKEN": "your-app-token-here"
         }
       }
     }
   }
   ```

3. **Get QuickBase Tokens:**

   - **User Token**: Go to QuickBase → Settings → My Preferences → Manage Tokens
   - **App Token**: Go to QuickBase App → Settings → App Management → App Tokens

4. **Restart Cursor** to load the MCP server

## Available Tools

### `quickbase_parse_url`

Parse a QuickBase URL to extract application ID, table ID, and record ID.

**Parameters:**
- `url` (required): QuickBase URL to parse

**Example:**
```json
{
  "url": "https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418"
}
```

### `quickbase_query_records`

Query records from a QuickBase table.

**Parameters:**
- `app_id` (required): QuickBase application ID
- `table_id` (required): QuickBase table ID
- `query` (optional): QuickBase query string (e.g., `{3.EX.123}`)
- `url` (optional): QuickBase URL (will extract app_id and table_id)

**Example:**
```json
{
  "app_id": "bfd7gf8wa",
  "table_id": "bfd7g2jar",
  "query": "{3.EX.123}"
}
```

### `quickbase_get_record`

Get a specific record by ID.

**Parameters:**
- `app_id` (required): QuickBase application ID
- `table_id` (required): QuickBase table ID
- `record_id` (required): Record ID to retrieve
- `url` (optional): QuickBase URL (will extract IDs)

**Example:**
```json
{
  "app_id": "bfd7gf8wa",
  "table_id": "bfd7g2jar",
  "record_id": "7418"
}
```

### `quickbase_create_record`

Create a new record in a QuickBase table.

**Parameters:**
- `app_id` (required): QuickBase application ID
- `table_id` (required): QuickBase table ID
- `fields` (required): Field values as object (e.g., `{"3": "value", "6": 123}`)
- `url` (optional): QuickBase URL (will extract app_id and table_id)

**Example:**
```json
{
  "app_id": "bfd7gf8wa",
  "table_id": "bfd7g2jar",
  "fields": {
    "3": "New Record",
    "6": 123
  }
}
```

### `quickbase_update_record`

Update an existing record.

**Parameters:**
- `app_id` (required): QuickBase application ID
- `table_id` (required): QuickBase table ID
- `record_id` (required): Record ID to update
- `fields` (required): Field values to update
- `url` (optional): QuickBase URL (will extract IDs)

**Example:**
```json
{
  "app_id": "bfd7gf8wa",
  "table_id": "bfd7g2jar",
  "record_id": "7418",
  "fields": {
    "3": "Updated Value"
  }
}
```

### `quickbase_get_table_schema`

Get table schema/metadata.

**Parameters:**
- `app_id` (required): QuickBase application ID
- `table_id` (required): QuickBase table ID
- `url` (optional): QuickBase URL (will extract IDs)

**Example:**
```json
{
  "app_id": "bfd7gf8wa",
  "table_id": "bfd7g2jar"
}
```

## Usage Examples

### Parse a QuickBase URL

```
Use quickbase_parse_url with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418"
```

### Query Records

```
Use quickbase_query_records with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/", query="{3.EX.123}"
```

### Get a Record

```
Use quickbase_get_record with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?rid=7418"
```

### Get Table Schema

```
Use quickbase_get_table_schema with url="https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/"
```

## QuickBase API Documentation

- **API v1 Documentation**: https://developer.quickbase.com/
- **Authentication**: https://developer.quickbase.com/authentication
- **Query Syntax**: https://developer.quickbase.com/operation/query

## Testing

Test the MCP server using the MCP Inspector:

```bash
npm test
```

Or run directly:

```bash
npm start
```

## Troubleshooting

### Authentication Errors

- Verify `QUICKBASE_USER_TOKEN` or `QUICKBASE_APP_TOKEN` is set correctly
- Check token permissions in QuickBase
- Ensure realm matches your QuickBase instance

### URL Parsing Issues

- Use `quickbase_parse_url` to verify URL structure
- Ensure URLs follow QuickBase navigation format

### API Errors

- Check QuickBase API status
- Verify app/table IDs are correct
- Review field IDs in table schema

---

**Author:** Augustine Jolliffe
**License:** MIT
