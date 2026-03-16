/**
 * Sample JavaScript code for testing code analysis capabilities.
 *
 * This file contains various code patterns for testing JARVIS framework
 * code analysis tools.
 */

class SampleClass {
    /**
     * Initialize sample class.
     * @param {string} name - Name of the instance
     * @param {number} value - Initial value
     */
    constructor(name, value = 0) {
        this.name = name;
        this.value = value;
        this.data = [];
    }

    /**
     * Add item to data array.
     * @param {string} key - Item key
     * @param {string} value - Item value
     */
    addItem(key, value) {
        this.data.push({ key, value });
    }

    /**
     * Get current value.
     * @returns {number} Current value
     */
    getValue() {
        return this.value;
    }

    /**
     * Process data and return values.
     * @returns {string[]} List of processed values
     */
    processData() {
        return this.data.map(item => item.value);
    }
}

/**
 * Sample function for testing.
 * @param {number} x - First number
 * @param {number} y - Second number
 * @returns {number} Sum of x and y
 */
function sampleFunction(x, y) {
    return x + y;
}

/**
 * Process a file and return contents.
 * @param {string} filepath - Path to file
 * @returns {Promise<string>} File contents
 */
async function processFile(filepath) {
    try {
        const fs = require('fs').promises;
        const contents = await fs.readFile(filepath, 'utf-8');
        return contents;
    } catch (error) {
        return null;
    }
}

// Sample usage
if (require.main === module) {
    const obj = new SampleClass("test", 42);
    obj.addItem("key1", "value1");
    obj.addItem("key2", "value2");

    const result = sampleFunction(10, 20);
    console.log(`Result: ${result}`);

    const processed = obj.processData();
    console.log(`Processed: ${processed}`);
}

module.exports = { SampleClass, sampleFunction, processFile };
