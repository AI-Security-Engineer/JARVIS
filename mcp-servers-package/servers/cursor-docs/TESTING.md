# Testing the Cursor Docs MCP Server

## Configuration Status

The MCP server has been configured in Cursor at:
`~/.config/Cursor/User/mcp.json`

## Testing Steps

### 1. Restart Cursor

After adding the MCP server configuration, you need to restart Cursor for the changes to take effect.

### 2. Verify Server is Loaded

1. Open Cursor
2. Open the Command Palette (`Ctrl+Shift+P` or `Cmd+Shift+P`)
3. Type "MCP" and look for MCP-related commands
4. Check the Cursor output/logs to see if the server started successfully

### 3. Test the Server in Cursor Chat

Once Cursor has restarted, try these prompts in the Cursor chat:

#### Test 1: Fetch Documentation
```
Can you fetch the latest Cursor documentation for me?
```

#### Test 2: Search Documentation
```
Search the Cursor documentation for "MCP server"
```

#### Test 3: Get Document Structure
```
What sections are available in the Cursor documentation?
```

### 4. Verify Server is Working

The server should:
- Respond to tool calls from Cursor
- Fetch documentation from cursor.com/docs
- Return structured content

### 5. Troubleshooting

If the server doesn't work:

1. **Check Server Logs**: Look in Cursor's output panel for MCP-related errors
2. **Verify Path**: Ensure the path in `mcp.json` is correct and the file exists
3. **Test Server Directly**: Run `npm test` in the server directory to use the MCP Inspector
4. **Check Dependencies**: Ensure all npm packages are installed (`npm install`)

### Manual Server Test

To test the server independently:

```bash
cd /home/tgg/Cursor_Projects/JARVIS/cursor-docs-mcp-server
npm test
```

This will start the MCP Inspector which allows you to interact with the server directly.

## Expected Behavior

When working correctly:
- Cursor should recognize the MCP server tools
- Tool calls should return documentation content
- Search should find relevant sections
- Cache should improve performance on repeated requests
