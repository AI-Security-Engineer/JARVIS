#!/usr/bin/env node
/**
 * Cursor Documentation MCP Server
 * Fetches and provides access to the latest Cursor documentation from https://cursor.com/docs
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ListResourcesRequestSchema,
  ReadResourceRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import axios from "axios";
import * as cheerio from "cheerio";
import { z } from "zod";

const CURSOR_DOCS_BASE_URL = "https://cursor.com/docs";
const CURSOR_DOCS_API_URL = "https://cursor.com/docs/api";
const CURSOR_DOCS_LEARN_URL = "https://cursor.com/learn";

// Support multiple documentation sources
const DOCUMENTATION_SOURCES = {
  main: CURSOR_DOCS_BASE_URL,
  api: CURSOR_DOCS_API_URL,
  learn: CURSOR_DOCS_LEARN_URL,
};

interface DocSection {
  title: string;
  content: string;
  url: string;
  headings: string[];
}

interface DocPage {
  url: string;
  title: string;
  content: string;
  sections: DocSection[];
  headings: string[];
  lastFetched: string;
}

// In-memory cache for documentation pages
const docCache = new Map<string, DocPage>();

/**
 * Fetch and parse a documentation page from Cursor
 */
async function fetchDocPage(url: string): Promise<DocPage> {
  // Check cache first
  const cached = docCache.get(url);
  if (cached) {
    return cached;
  }

  try {
    const response = await axios.get(url, {
      headers: {
        "User-Agent": "Mozilla/5.0 (compatible; CursorDocsMCP/1.0)",
      },
      timeout: 10000,
    });

    const $ = cheerio.load(response.data);

    // Extract title
    const title = $("title").text().trim() ||
                  $("h1").first().text().trim() ||
                  "Cursor Documentation";

    // Extract main content - try multiple selectors
    let mainContent = "";
    const contentSelectors = [
      "main article",
      "main",
      "article",
      ".content",
      "#content",
      "body",
    ];

    for (const selector of contentSelectors) {
      const content = $(selector);
      if (content.length > 0) {
        mainContent = content.text().trim();
        if (mainContent.length > 100) {
          break;
        }
      }
    }

    // Extract headings
    const headings: string[] = [];
    $("h1, h2, h3, h4, h5, h6").each((_, el) => {
      const headingText = $(el).text().trim();
      if (headingText) {
        headings.push(headingText);
      }
    });

    // Extract sections
    const sections: DocSection[] = [];
    $("section, article, .section").each((_, el) => {
      const sectionTitle = $(el).find("h1, h2, h3").first().text().trim();
      const sectionContent = $(el).text().trim();
      if (sectionContent && sectionContent.length > 50) {
        sections.push({
          title: sectionTitle || "Untitled Section",
          content: sectionContent,
          url: url,
          headings: [],
        });
      }
    });

    // If no sections found, create one from main content
    if (sections.length === 0 && mainContent) {
      sections.push({
        title: title,
        content: mainContent,
        url: url,
        headings: headings.slice(0, 10), // Limit headings
      });
    }

    const docPage: DocPage = {
      url,
      title,
      content: mainContent,
      sections,
      headings,
      lastFetched: new Date().toISOString(),
    };

    // Cache the result
    docCache.set(url, docPage);
    return docPage;
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        `Failed to fetch documentation from ${url}: ${error.message}`
      );
    }
    throw error;
  }
}

/**
 * Search for text within documentation content
 */
function searchInContent(content: string, query: string): boolean {
  const normalizedContent = content.toLowerCase();
  const normalizedQuery = query.toLowerCase();
  return normalizedContent.includes(normalizedQuery);
}

// Initialize MCP Server
const server = new Server(
  {
    name: "cursor-docs-mcp-server",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
      resources: {},
    },
  }
);

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "fetch_docs",
        description:
          "Fetch the latest documentation from a Cursor documentation URL. Supports /docs, /docs/api, and /learn. Defaults to https://cursor.com/docs if no URL is provided.",
        inputSchema: {
          type: "object",
          properties: {
            url: {
              type: "string",
              description: "The URL of the documentation page to fetch. Use 'main', 'api', or 'learn' for standard sections, or provide full URL. Defaults to https://cursor.com/docs",
              default: CURSOR_DOCS_BASE_URL,
            },
            source: {
              type: "string",
              description: "Documentation source: 'main', 'api', or 'learn' (optional, overrides URL if provided)",
              enum: ["main", "api", "learn"],
            },
          },
        },
      },
      {
        name: "search_docs",
        description:
          "Search for specific content within the Cursor documentation. Fetches the page if not already cached.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "The search query to find in the documentation",
            },
            url: {
              type: "string",
              description:
                "The URL of the documentation page to search. Defaults to https://cursor.com/docs",
              default: CURSOR_DOCS_BASE_URL,
            },
          },
          required: ["query"],
        },
      },
      {
        name: "get_doc_sections",
        description:
          "Get all sections from a documentation page. Useful for understanding the structure of the docs.",
        inputSchema: {
          type: "object",
          properties: {
            url: {
              type: "string",
              description:
                "The URL of the documentation page. Defaults to https://cursor.com/docs",
              default: CURSOR_DOCS_BASE_URL,
            },
          },
        },
      },
      {
        name: "clear_cache",
        description: "Clear the documentation cache to force fresh fetches.",
        inputSchema: {
          type: "object",
          properties: {},
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "fetch_docs": {
        let url = (args?.url as string) || CURSOR_DOCS_BASE_URL;
        const source = args?.source as string | undefined;

        // Resolve source shortcut
        if (source && DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES]) {
          url = DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES];
        }

        const docPage = await fetchDocPage(url);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  title: docPage.title,
                  url: docPage.url,
                  content: docPage.content.substring(0, 5000), // Limit content length
                  sectionsCount: docPage.sections.length,
                  headings: docPage.headings.slice(0, 20),
                  lastFetched: docPage.lastFetched,
                  fullContentAvailable: docPage.content.length > 5000,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "search_docs": {
        const query = args?.query as string;
        let url = (args?.url as string) || CURSOR_DOCS_BASE_URL;
        const source = args?.source as string | undefined;

        // Resolve source shortcut
        if (source && DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES]) {
          url = DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES];
        }

        if (!query) {
          throw new Error("Search query is required");
        }

        const docPage = await fetchDocPage(url);
        const matches: Array<{
          section: string;
          excerpt: string;
          relevance: number;
        }> = [];

        // Search in main content
        if (searchInContent(docPage.content, query)) {
          const index = docPage.content.toLowerCase().indexOf(query.toLowerCase());
          const start = Math.max(0, index - 100);
          const end = Math.min(docPage.content.length, index + query.length + 100);
          const excerpt = docPage.content.substring(start, end);

          matches.push({
            section: "Main Content",
            excerpt: `...${excerpt}...`,
            relevance: 1.0,
          });
        }

        // Search in sections
        for (const section of docPage.sections) {
          if (searchInContent(section.content, query)) {
            const index = section.content.toLowerCase().indexOf(query.toLowerCase());
            const start = Math.max(0, index - 100);
            const end = Math.min(section.content.length, index + query.length + 100);
            const excerpt = section.content.substring(start, end);

            matches.push({
              section: section.title,
              excerpt: `...${excerpt}...`,
              relevance: 0.8,
            });
          }
        }

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  query,
                  url,
                  matchesFound: matches.length,
                  matches,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "get_doc_sections": {
        let url = (args?.url as string) || CURSOR_DOCS_BASE_URL;
        const source = args?.source as string | undefined;

        // Resolve source shortcut
        if (source && DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES]) {
          url = DOCUMENTATION_SOURCES[source as keyof typeof DOCUMENTATION_SOURCES];
        }
        const docPage = await fetchDocPage(url);

        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  url: docPage.url,
                  title: docPage.title,
                  sections: docPage.sections.map((s) => ({
                    title: s.title,
                    contentLength: s.content.length,
                    headings: s.headings,
                  })),
                  totalSections: docPage.sections.length,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      case "clear_cache": {
        docCache.clear();
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify(
                {
                  message: "Cache cleared successfully",
                  cacheSize: 0,
                },
                null,
                2
              ),
            },
          ],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    const errorMessage =
      error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(
            {
              error: errorMessage,
              tool: name,
            },
            null,
            2
          ),
        },
      ],
      isError: true,
    };
  }
});

// List available resources
server.setRequestHandler(ListResourcesRequestSchema, async () => {
  return {
    resources: [
      {
        uri: "cursor://docs/main",
        name: "Cursor Main Documentation",
        description: "The main Cursor documentation page",
        mimeType: "text/markdown",
      },
    ],
  };
});

// Handle resource reads
server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
  const { uri } = request.params;

  if (uri === "cursor://docs/main") {
    const docPage = await fetchDocPage(CURSOR_DOCS_BASE_URL);
    return {
      contents: [
        {
          uri,
          mimeType: "text/markdown",
          text: `# ${docPage.title}\n\n${docPage.content}`,
        },
      ],
    };
  }

  throw new Error(`Unknown resource: ${uri}`);
});

// Error handling
server.onerror = (error) => {
  console.error("[MCP Error]", error);
};

process.on("SIGINT", async () => {
  await server.close();
  process.exit(0);
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Cursor Docs MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Failed to start server:", error);
  process.exit(1);
});
