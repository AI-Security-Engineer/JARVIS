/**
 * Model API Client
 * Real API integration for Claude, GPT, and other models
 *
 * @author JARVIS MCP Framework
 * @version 1.0.0
 * @date 2025-12-04
 */

import * as https from 'https';
import * as http from 'http';

// ============================================================================
// Type Definitions
// ============================================================================

export interface ModelResponse {
  content: string;
  prompt_tokens: number;
  completion_tokens: number;
  latency_ms: number;
  time_to_first_byte_ms: number;
  model_used: string;
  error?: string;
}

export interface APIConfig {
  anthropic_api_key?: string;
  openai_api_key?: string;
  use_mock?: boolean;
}

interface AnthropicResponse {
  content: Array<{ type: string; text: string }>;
  usage: {
    input_tokens: number;
    output_tokens: number;
  };
  model: string;
}

interface OpenAIResponse {
  choices: Array<{ message: { content: string } }>;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
  };
  model: string;
}

// ============================================================================
// API Client Class
// ============================================================================

export class ModelAPIClient {
  private anthropicKey: string | undefined;
  private openaiKey: string | undefined;
  private useMock: boolean;

  constructor(config?: APIConfig) {
    this.anthropicKey = config?.anthropic_api_key || process.env.ANTHROPIC_API_KEY;
    this.openaiKey = config?.openai_api_key || process.env.OPENAI_API_KEY;
    this.useMock = config?.use_mock ?? (!this.anthropicKey && !this.openaiKey);

    if (this.useMock) {
      console.log('⚠️  No API keys found - using mock responses');
    }
  }

  /**
   * Call a model with the given prompt
   */
  async callModel(
    model: string,
    prompt: string,
    maxTokens: number = 2000,
    temperature: number = 0
  ): Promise<ModelResponse> {
    if (this.useMock) {
      return this.mockCall(model, prompt);
    }

    const startTime = Date.now();
    let ttfb = 0;

    try {
      if (model.startsWith('claude')) {
        return await this.callAnthropic(model, prompt, maxTokens, temperature, startTime);
      } else if (model.startsWith('gpt')) {
        return await this.callOpenAI(model, prompt, maxTokens, temperature, startTime);
      } else {
        // Unknown model - use mock
        console.log(`⚠️  Unknown model ${model} - using mock`);
        return this.mockCall(model, prompt);
      }
    } catch (error) {
      const latency = Date.now() - startTime;
      return {
        content: '',
        prompt_tokens: 0,
        completion_tokens: 0,
        latency_ms: latency,
        time_to_first_byte_ms: ttfb || latency,
        model_used: model,
        error: (error as Error).message,
      };
    }
  }

  /**
   * Call Anthropic Claude API
   */
  private async callAnthropic(
    model: string,
    prompt: string,
    maxTokens: number,
    temperature: number,
    startTime: number
  ): Promise<ModelResponse> {
    if (!this.anthropicKey) {
      return this.mockCall(model, prompt);
    }

    // Map model names to Anthropic model IDs
    const modelMap: Record<string, string> = {
      'claude-3-opus': 'claude-3-opus-20240229',
      'claude-3-5-sonnet': 'claude-3-5-sonnet-20241022',
      'claude-3-sonnet': 'claude-3-sonnet-20240229',
      'claude-3-haiku': 'claude-3-haiku-20240307',
    };

    const modelId = modelMap[model] || model;

    const requestBody = JSON.stringify({
      model: modelId,
      max_tokens: maxTokens,
      temperature: temperature,
      messages: [{ role: 'user', content: prompt }],
    });

    return new Promise((resolve) => {
      let ttfb = 0;
      let responseData = '';

      const req = https.request(
        {
          hostname: 'api.anthropic.com',
          path: '/v1/messages',
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'x-api-key': this.anthropicKey!,
            'anthropic-version': '2023-06-01',
          },
        },
        (res) => {
          ttfb = Date.now() - startTime;

          res.on('data', (chunk) => {
            responseData += chunk;
          });

          res.on('end', () => {
            const latency = Date.now() - startTime;

            try {
              const response: AnthropicResponse = JSON.parse(responseData);
              const content = response.content
                .filter((c) => c.type === 'text')
                .map((c) => c.text)
                .join('');

              resolve({
                content,
                prompt_tokens: response.usage.input_tokens,
                completion_tokens: response.usage.output_tokens,
                latency_ms: latency,
                time_to_first_byte_ms: ttfb,
                model_used: response.model,
              });
            } catch (e) {
              resolve({
                content: '',
                prompt_tokens: 0,
                completion_tokens: 0,
                latency_ms: latency,
                time_to_first_byte_ms: ttfb,
                model_used: model,
                error: `Parse error: ${responseData.substring(0, 200)}`,
              });
            }
          });
        }
      );

      req.on('error', (error) => {
        resolve({
          content: '',
          prompt_tokens: 0,
          completion_tokens: 0,
          latency_ms: Date.now() - startTime,
          time_to_first_byte_ms: 0,
          model_used: model,
          error: error.message,
        });
      });

      req.write(requestBody);
      req.end();
    });
  }

  /**
   * Call OpenAI GPT API
   */
  private async callOpenAI(
    model: string,
    prompt: string,
    maxTokens: number,
    temperature: number,
    startTime: number
  ): Promise<ModelResponse> {
    if (!this.openaiKey) {
      return this.mockCall(model, prompt);
    }

    // Map model names to OpenAI model IDs
    const modelMap: Record<string, string> = {
      'gpt-4o': 'gpt-4o',
      'gpt-4o-mini': 'gpt-4o-mini',
      'gpt-4-turbo': 'gpt-4-turbo',
      'gpt-3.5-turbo': 'gpt-3.5-turbo',
    };

    const modelId = modelMap[model] || model;

    const requestBody = JSON.stringify({
      model: modelId,
      max_tokens: maxTokens,
      temperature: temperature,
      messages: [{ role: 'user', content: prompt }],
    });

    return new Promise((resolve) => {
      let ttfb = 0;
      let responseData = '';

      const req = https.request(
        {
          hostname: 'api.openai.com',
          path: '/v1/chat/completions',
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${this.openaiKey}`,
          },
        },
        (res) => {
          ttfb = Date.now() - startTime;

          res.on('data', (chunk) => {
            responseData += chunk;
          });

          res.on('end', () => {
            const latency = Date.now() - startTime;

            try {
              const response: OpenAIResponse = JSON.parse(responseData);
              const content = response.choices[0]?.message?.content || '';

              resolve({
                content,
                prompt_tokens: response.usage.prompt_tokens,
                completion_tokens: response.usage.completion_tokens,
                latency_ms: latency,
                time_to_first_byte_ms: ttfb,
                model_used: response.model,
              });
            } catch (e) {
              resolve({
                content: '',
                prompt_tokens: 0,
                completion_tokens: 0,
                latency_ms: latency,
                time_to_first_byte_ms: ttfb,
                model_used: model,
                error: `Parse error: ${responseData.substring(0, 200)}`,
              });
            }
          });
        }
      );

      req.on('error', (error) => {
        resolve({
          content: '',
          prompt_tokens: 0,
          completion_tokens: 0,
          latency_ms: Date.now() - startTime,
          time_to_first_byte_ms: 0,
          model_used: model,
          error: error.message,
        });
      });

      req.write(requestBody);
      req.end();
    });
  }

  /**
   * Mock API call for testing without real API keys
   */
  private mockCall(model: string, prompt: string): Promise<ModelResponse> {
    const baseLatency: Record<string, number> = {
      'claude-3-opus': 3000,
      'claude-3-5-sonnet': 1500,
      'claude-3-haiku': 500,
      'gpt-4o': 2000,
      'gpt-4o-mini': 800,
      'gpt-3.5-turbo': 600,
    };

    const latency = (baseLatency[model] || 1000) + Math.random() * 500;
    const ttfb = latency * 0.3;
    const promptTokens = Math.ceil(prompt.length / 4);
    const completionTokens = Math.floor(Math.random() * 500) + 200;

    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({
          content: `[Mock response from ${model}] This is a simulated response for benchmarking purposes. In production with API keys configured, this would contain actual model output for the prompt.`,
          prompt_tokens: promptTokens,
          completion_tokens: completionTokens,
          latency_ms: latency,
          time_to_first_byte_ms: ttfb,
          model_used: model,
        });
      }, 50); // Minimal delay for mock
    });
  }

  /**
   * Check which APIs are available
   */
  getAvailableAPIs(): { anthropic: boolean; openai: boolean; mock: boolean } {
    return {
      anthropic: !!this.anthropicKey,
      openai: !!this.openaiKey,
      mock: this.useMock,
    };
  }

  /**
   * Test API connectivity
   */
  async testConnectivity(): Promise<Record<string, boolean>> {
    const results: Record<string, boolean> = {};

    if (this.anthropicKey) {
      try {
        const response = await this.callAnthropic(
          'claude-3-haiku',
          'Say "OK" and nothing else.',
          10,
          0,
          Date.now()
        );
        results['anthropic'] = !response.error;
      } catch {
        results['anthropic'] = false;
      }
    }

    if (this.openaiKey) {
      try {
        const response = await this.callOpenAI(
          'gpt-3.5-turbo',
          'Say "OK" and nothing else.',
          10,
          0,
          Date.now()
        );
        results['openai'] = !response.error;
      } catch {
        results['openai'] = false;
      }
    }

    return results;
  }
}

// Export singleton instance
let clientInstance: ModelAPIClient | null = null;

export function getAPIClient(config?: APIConfig): ModelAPIClient {
  if (!clientInstance || config) {
    clientInstance = new ModelAPIClient(config);
  }
  return clientInstance;
}
