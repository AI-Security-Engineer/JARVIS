/** @type {import('jest').Config} */
export default {
  preset: 'ts-jest/presets/default-esm',
  testEnvironment: 'node',
  extensionsToTreatAsEsm: ['.ts'],
  moduleNameMapper: {
    '^(\\.{1,2}/.*)\\.js$': '$1',
  },
  transform: {
    '^.+\\.ts$': ['ts-jest', {
      useESM: true,
      tsconfig: {
        module: 'nodenext',
        moduleResolution: 'nodenext',
        target: 'ES2022',
        lib: ['ES2022'],
        isolatedModules: true,
      },
      diagnostics: {
        ignoreCodes: [151002],  // Ignore isolatedModules warning
      },
    }],
  },
  testMatch: ['**/tests/**/*.test.ts'],
  collectCoverageFrom: [
    'utils/**/*.ts',
    'index.ts',
    '!**/*.d.ts',
    '!**/node_modules/**',
    '!utils.ts',  // Exclude utils.ts from coverage as it's a utility file
  ],
  coverageDirectory: 'test-reports/coverage',
  coverageReporters: ['text', 'lcov', 'html'],
  testTimeout: 10000,
  transformIgnorePatterns: [
    'node_modules/(?!(@modelcontextprotocol)/)',
  ],
};
