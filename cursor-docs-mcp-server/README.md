# Cursor Documentation MCP Server

An MCP (Model Context Protocol) server that fetches and provides access to the latest Cursor documentation from [https://cursor.com/docs](https://cursor.com/docs).

## Features

- **Fetch Documentation**: Retrieve the latest documentation from any Cursor docs URL
- **Search Documentation**: Search for specific content within documentation pages
- **Get Document Structure**: Retrieve sections and headings from documentation pages
- **Caching**: In-memory caching for improved performance
- **Resource Access**: Access documentation as MCP resources

## Installation

```bash
cd cursor-docs-mcp-server
npm install
```

## Development

```bash
# Run the server
npm start

# Run in development mode with watch
npm run dev

# Test with MCP Inspector
npm test

# Build TypeScript
npm run build
```

## Configuration

Add this to your MCP client configuration (e.g., `~/.cursor/mcp.json` or your Cursor settings):

```json
{
  "mcpServers": {
    "cursor-docs": {
      "command": "tsx",
      "args": ["/path/to/cursor-docs-mcp-server/index.ts"]
    }
  }
}
```

Or if you've built the project:

```json
{
  "mcpServers": {
    "cursor-docs": {
      "command": "node",
      "args": ["/path/to/cursor-docs-mcp-server/dist/index.js"]
    }
  }
}
```

## Available Tools

### 1. `fetch_docs`

Fetches documentation from a Cursor documentation URL.

**Parameters:**
- `url` (optional): The URL of the documentation page. Defaults to `https://cursor.com/docs`

**Example:**
```json
{
  "tool": "fetch_docs",
  "arguments": {
    "url": "https://cursor.com/docs"
  }
}
```

### 2. `search_docs`

Searches for specific content within the Cursor documentation.

**Parameters:**
- `query` (required): The search query to find in the documentation
- `url` (optional): The URL of the documentation page. Defaults to `https://cursor.com/docs`

**Example:**
```json
{
  "tool": "search_docs",
  "arguments": {
    "query": "MCP server",
    "url": "https://cursor.com/docs"
  }
}
```

### 3. `get_doc_sections`

Gets all sections from a documentation page, useful for understanding the structure.

**Parameters:**
- `url` (optional): The URL of the documentation page. Defaults to `https://cursor.com/docs`

**Example:**
```json
{
  "tool": "get_doc_sections",
  "arguments": {
    "url": "https://cursor.com/docs"
  }
}
```

### 4. `clear_cache`

Clears the documentation cache to force fresh fetches.

**Example:**
```json
{
  "tool": "clear_cache",
  "arguments": {}
}
```

## Available Resources

### `cursor://docs/main`

Access the main Cursor documentation page as a resource.

## Architecture

The server implements:

- **HTTP Client**: Uses Axios to fetch documentation pages
- **HTML Parsing**: Uses Cheerio to parse and extract content from HTML
- **Caching**: In-memory cache to avoid repeated fetches
- **Error Handling**: Comprehensive error handling for network and parsing errors
- **Type Safety**: Full TypeScript implementation with Zod schema validation

## Project Structure

```
cursor-docs-mcp-server/
├── index.ts          # Main server implementation
├── package.json      # Dependencies and scripts
├── tsconfig.json     # TypeScript configuration
├── README.md         # This file
└── .gitignore        # Git ignore rules
```

## Dependencies

- `@modelcontextprotocol/sdk`: MCP SDK for server implementation
- `axios`: HTTP client for fetching documentation
- `cheerio`: HTML parsing and manipulation
- `zod`: Schema validation

## Development Dependencies

- `typescript`: TypeScript compiler
- `tsx`: TypeScript execution for development
- `@types/node`: Node.js type definitions

## License

This project is part of the JARVIS framework for Candescent Financial Services.

## Created

2025-11-22
