/**
 * Node.js Polyfills for MCP Server
 *
 * Provides compatibility for Node.js 18.x which lacks some Web API globals
 * that are required by undici (used by axios/cheerio).
 *
 * This file MUST be imported FIRST before any other imports.
 */

// Polyfill for File global (required by undici in Node.js 18.x)
// Node.js 20+ has File natively, but 18.x doesn't
if (typeof globalThis.File === 'undefined') {
  // Use a minimal File implementation
  class FilePolyfill extends Blob {
    name: string;
    lastModified: number;
    webkitRelativePath: string;

    constructor(
      fileBits: any[],
      fileName: string,
      options?: { type?: string; lastModified?: number }
    ) {
      super(fileBits, options);
      this.name = fileName;
      this.lastModified = options?.lastModified ?? Date.now();
      this.webkitRelativePath = '';
    }
  }

  // @ts-ignore - Setting global
  globalThis.File = FilePolyfill;
}

// Polyfill for FormData if not available
if (typeof globalThis.FormData === 'undefined') {
  // Basic FormData polyfill
  class FormDataPolyfill {
    private data: Map<string, any> = new Map();

    append(name: string, value: any, filename?: string): void {
      this.data.set(name, { value, filename });
    }

    delete(name: string): void {
      this.data.delete(name);
    }

    get(name: string): any {
      return this.data.get(name)?.value;
    }

    getAll(name: string): any[] {
      const entry = this.data.get(name);
      return entry ? [entry.value] : [];
    }

    has(name: string): boolean {
      return this.data.has(name);
    }

    set(name: string, value: any, filename?: string): void {
      this.data.set(name, { value, filename });
    }

    *entries(): IterableIterator<[string, any]> {
      for (const [key, entry] of this.data) {
        yield [key, entry.value];
      }
    }

    *keys(): IterableIterator<string> {
      yield* this.data.keys();
    }

    *values(): IterableIterator<any> {
      for (const entry of this.data.values()) {
        yield entry.value;
      }
    }

    forEach(callback: (value: any, key: string, parent: FormDataPolyfill) => void): void {
      this.data.forEach((entry, key) => callback(entry.value, key, this));
    }
  }

  // @ts-ignore - Setting global
  globalThis.FormData = FormDataPolyfill;
}

export {};
