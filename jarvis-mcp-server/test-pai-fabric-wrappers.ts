#!/usr/bin/env node
/**
 * JARVIS PAI and Fabric Wrapper Integration Tests
 * Tests wrapper instantiation, basic operations, error handling, and MCP integration
 *
 * @package Jarvis_MCP
 * @version 1.0.0
 */

import { JARVISPAIWrapper } from './wrappers/pai-wrapper.js';
import { JARVISFabricWrapper } from './wrappers/fabric-wrapper.js';
import * as path from 'path';
import * as fs from 'fs/promises';

const JARVIS_ROOT = process.env.JARVIS_ROOT || path.resolve(process.cwd(), '..');
const TEST_DIR = path.join(JARVIS_ROOT, 'jarvis-mcp-server', '.test-output');

interface TestResult {
  name: string;
  passed: boolean;
  error?: string;
  details?: any;
}

const testResults: TestResult[] = [];

async function ensureTestDir() {
  await fs.mkdir(TEST_DIR, { recursive: true });
}

function recordTest(name: string, passed: boolean, error?: string, details?: any) {
  testResults.push({ name, passed, error, details });
  const icon = passed ? '✅' : '❌';
  console.log(`${icon} ${name}`);
  if (error) {
    console.log(`   Error: ${error}`);
  }
  if (details) {
    console.log(`   Details: ${JSON.stringify(details, null, 2)}`);
  }
}

async function testPAIWrapperInstantiation() {
  console.log('\n📦 Test 1: PAI Wrapper Instantiation');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISPAIWrapper();
    recordTest('PAI Wrapper Instantiation', true, undefined, {
      wrapperName: (wrapper as any).wrapperName,
      basePath: (wrapper as any).basePath
    });
    return true;
  } catch (error: any) {
    recordTest('PAI Wrapper Instantiation', false, error.message);
    return false;
  }
}

async function testPAIListHosts() {
  console.log('\n📋 Test 2: PAI List Hosts');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISPAIWrapper();
    const result = await wrapper.listHosts();

    if (result.success) {
      recordTest('PAI List Hosts', true, undefined, {
        hostCount: result.data?.hosts?.length || 0,
        hosts: result.data?.hosts
      });
      return true;
    } else {
      recordTest('PAI List Hosts', false, result.error?.message, result.error);
      return false;
    }
  } catch (error: any) {
    recordTest('PAI List Hosts', false, error.message);
    return false;
  }
}

async function testPAIListAgents() {
  console.log('\n🤖 Test 3: PAI List Agents');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISPAIWrapper();
    const result = await wrapper.manageAgent({ action: 'list' });

    if (result.success) {
      recordTest('PAI List Agents', true, undefined, {
        agentCount: result.data?.agents?.length || 0
      });
      return true;
    } else {
      // This might fail if PAI directory structure doesn't exist - that's okay
      recordTest('PAI List Agents', result.error?.code === 'PAI_AGENTS_NOT_FOUND',
        result.error?.message, result.error);
      return result.error?.code === 'PAI_AGENTS_NOT_FOUND';
    }
  } catch (error: any) {
    recordTest('PAI List Agents', false, error.message);
    return false;
  }
}

async function testFabricWrapperInstantiation() {
  console.log('\n📦 Test 4: Fabric Wrapper Instantiation');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISFabricWrapper();
    recordTest('Fabric Wrapper Instantiation', true, undefined, {
      wrapperName: (wrapper as any).wrapperName,
      basePath: (wrapper as any).basePath
    });
    return true;
  } catch (error: any) {
    recordTest('Fabric Wrapper Instantiation', false, error.message);
    return false;
  }
}

async function testFabricListPatterns() {
  console.log('\n📋 Test 5: Fabric List Patterns');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISFabricWrapper();
    const result = await wrapper.listPatterns();

    if (result.success) {
      recordTest('Fabric List Patterns', true, undefined, {
        patternCount: result.data?.patterns?.length || 0,
        patternsPath: result.data?.patternsPath
      });
      return true;
    } else {
      // This might fail if Fabric patterns directory doesn't exist - that's okay
      recordTest('Fabric List Patterns', result.error?.code === 'FABRIC_PATTERNS_NOT_FOUND',
        result.error?.message, result.error);
      return result.error?.code === 'FABRIC_PATTERNS_NOT_FOUND';
    }
  } catch (error: any) {
    recordTest('Fabric List Patterns', false, error.message);
    return false;
  }
}

async function testFabricValidatePattern() {
  console.log('\n✔️  Test 6: Fabric Validate Pattern (Non-existent)');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISFabricWrapper();
    const result = await wrapper.validatePattern({
      pattern_name: 'non-existent-pattern-test-12345'
    });

    // Should return an error for non-existent pattern
    if (!result.success && result.error) {
      recordTest('Fabric Validate Pattern (Error Handling)', true, undefined, {
        errorCode: result.error.code,
        errorMessage: result.error.message
      });
      return true;
    } else {
      recordTest('Fabric Validate Pattern (Error Handling)', false,
        'Expected error for non-existent pattern');
      return false;
    }
  } catch (error: any) {
    recordTest('Fabric Validate Pattern (Error Handling)', false, error.message);
    return false;
  }
}

async function testPAIErrorHandling() {
  console.log('\n🛡️  Test 7: PAI Error Handling');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISPAIWrapper();
    // Test with invalid path
    const result = await wrapper.manageContext({
      action: 'read',
      context_path: '/nonexistent/path/to/context'
    });

    // Should return an error response
    if (!result.success && result.error) {
      recordTest('PAI Error Handling', true, undefined, {
        errorCode: result.error.code,
        hasTimestamp: !!result.error.timestamp
      });
      return true;
    } else {
      recordTest('PAI Error Handling', false, 'Expected error response for invalid path');
      return false;
    }
  } catch (error: any) {
    recordTest('PAI Error Handling', false, error.message);
    return false;
  }
}

async function testFabricErrorHandling() {
  console.log('\n🛡️  Test 8: Fabric Error Handling');
  console.log('='.repeat(50));

  try {
    const wrapper = new JARVISFabricWrapper();
    // Test with invalid pattern
    const result = await wrapper.executePattern({
      pattern_name: 'invalid-pattern-xyz-123',
      target_path: '/tmp'
    });

    // Should return an error response
    if (!result.success && result.error) {
      recordTest('Fabric Error Handling', true, undefined, {
        errorCode: result.error.code,
        hasTimestamp: !!result.error.timestamp
      });
      return true;
    } else {
      recordTest('Fabric Error Handling', false, 'Expected error response for invalid pattern');
      return false;
    }
  } catch (error: any) {
    recordTest('Fabric Error Handling', false, error.message);
    return false;
  }
}

async function testMCPToolDefinitions() {
  console.log('\n🔧 Test 9: MCP Tool Definitions');
  console.log('='.repeat(50));

  try {
    // Import enhanced-tools to check tool definitions
    const { NEW_TOOL_DEFINITIONS } = await import('./enhanced-tools.js');

    const paiTools = NEW_TOOL_DEFINITIONS.filter(t => t.name.startsWith('jarvis_pai_'));
    const fabricTools = NEW_TOOL_DEFINITIONS.filter(t => t.name.startsWith('jarvis_fabric_'));

    const expectedPAITools = [
      'jarvis_pai_query_ai',
      'jarvis_pai_manage_context',
      'jarvis_pai_manage_agent',
      'jarvis_pai_list_hosts'
    ];

    const expectedFabricTools = [
      'jarvis_fabric_execute_pattern',
      'jarvis_fabric_list_patterns',
      'jarvis_fabric_validate_pattern'
    ];

    const allPAIToolsFound = expectedPAITools.every(name =>
      paiTools.some(t => t.name === name)
    );
    const allFabricToolsFound = expectedFabricTools.every(name =>
      fabricTools.some(t => t.name === name)
    );

    if (allPAIToolsFound && allFabricToolsFound) {
      recordTest('MCP Tool Definitions', true, undefined, {
        paiToolsFound: paiTools.length,
        fabricToolsFound: fabricTools.length,
        totalTools: paiTools.length + fabricTools.length
      });
      return true;
    } else {
      recordTest('MCP Tool Definitions', false,
        `Missing tools. PAI: ${allPAIToolsFound}, Fabric: ${allFabricToolsFound}`);
      return false;
    }
  } catch (error: any) {
    recordTest('MCP Tool Definitions', false, error.message);
    return false;
  }
}

async function runAllTests() {
  console.log('\n🧪 JARVIS PAI and Fabric Wrapper Integration Tests');
  console.log('='.repeat(50));
  console.log(`JARVIS_ROOT: ${JARVIS_ROOT}`);
  console.log(`TEST_DIR: ${TEST_DIR}\n`);

  await ensureTestDir();

  const tests = [
    testPAIWrapperInstantiation,
    testPAIListHosts,
    testPAIListAgents,
    testFabricWrapperInstantiation,
    testFabricListPatterns,
    testFabricValidatePattern,
    testPAIErrorHandling,
    testFabricErrorHandling,
    testMCPToolDefinitions
  ];

  let passed = 0;
  let failed = 0;

  for (const test of tests) {
    try {
      const result = await test();
      if (result) {
        passed++;
      } else {
        failed++;
      }
    } catch (error: any) {
      console.error(`Test ${test.name} threw exception:`, error);
      failed++;
    }
  }

  console.log('\n' + '='.repeat(50));
  console.log('📊 Test Summary');
  console.log('='.repeat(50));
  console.log(`Total Tests: ${testResults.length}`);
  console.log(`✅ Passed: ${passed}`);
  console.log(`❌ Failed: ${failed}`);
  console.log(`Success Rate: ${((passed / testResults.length) * 100).toFixed(1)}%`);

  // Save test results
  const resultsFile = path.join(TEST_DIR, 'pai-fabric-wrapper-test-results.json');
  await fs.writeFile(resultsFile, JSON.stringify({
    timestamp: new Date().toISOString(),
    summary: {
      total: testResults.length,
      passed,
      failed,
      successRate: (passed / testResults.length) * 100
    },
    results: testResults
  }, null, 2));

  console.log(`\n📄 Test results saved to: ${resultsFile}`);

  return failed === 0;
}

// Run tests if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  runAllTests()
    .then(success => {
      process.exit(success ? 0 : 1);
    })
    .catch(error => {
      console.error('Test runner error:', error);
      process.exit(1);
    });
}

export { runAllTests, testResults };
