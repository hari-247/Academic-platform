// API Client for backend communication
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_TIMEOUT = parseInt(import.meta.env.VITE_API_TIMEOUT || '30000', 10);

export interface ApiError {
  status: number;
  message: string;
  detail?: string;
}

interface RequestConfig {
  timeout?: number;
  headers?: Record<string, string>;
}

class ApiClient {
  private baseURL: string;
  private timeout: number;

  constructor(baseURL: string, timeout: number) {
    this.baseURL = baseURL;
    this.timeout = timeout;
    
    // Validate base URL
    if (!this.isValidUrl(baseURL)) {
      console.error(`Invalid API base URL: ${baseURL}. Using default.`);
      this.baseURL = 'http://localhost:8000';
    }
    
    console.log(`API Client initialized with base URL: ${this.baseURL}`);
  }

  private isValidUrl(url: string): boolean {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
  }

  private async request<T>(
    method: string,
    url: string,
    data?: any,
    config?: RequestConfig
  ): Promise<T> {
    const fullUrl = `${this.baseURL}${url}`;
    const timeout = config?.timeout || this.timeout;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    try {
      console.log(`[API] ${method} ${fullUrl}`, data || '');

      const response = await fetch(fullUrl, {
        method,
        headers: {
          'Content-Type': 'application/json',
          ...config?.headers,
        },
        body: data ? JSON.stringify(data) : undefined,
        credentials: 'include',
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw {
          status: response.status,
          message: this.getErrorMessage(response.status),
          detail: errorData.detail || errorData.message,
        } as ApiError;
      }

      const result = await response.json();
      console.log(`[API] Response:`, result);
      return result;
    } catch (error: any) {
      clearTimeout(timeoutId);

      if (error.name === 'AbortError') {
        const timeoutError: ApiError = {
          status: 408,
          message: 'Request timed out. Please try again.',
        };
        console.error('[API] Timeout error:', timeoutError);
        throw timeoutError;
      }

      if (error.status) {
        console.error('[API] HTTP error:', error);
        throw error as ApiError;
      }

      const networkError: ApiError = {
        status: 0,
        message: 'Unable to connect to server. Please check your internet connection.',
      };
      console.error('[API] Network error:', error);
      console.error('[API] Full URL was:', fullUrl);
      console.error('[API] Base URL:', this.baseURL);
      console.error('[API] Error details:', {
        name: error.name,
        message: error.message,
        stack: error.stack
      });
      throw networkError;
    }
  }

  private getErrorMessage(status: number): string {
    switch (status) {
      case 400:
        return 'Bad request. Please check your input.';
      case 404:
        return 'The requested resource was not found.';
      case 500:
        return 'An unexpected error occurred. Please try again later.';
      default:
        return `Request failed with status ${status}.`;
    }
  }

  async get<T>(url: string, config?: RequestConfig): Promise<T> {
    return this.request<T>('GET', url, undefined, config);
  }

  async post<T>(url: string, data?: any, config?: RequestConfig): Promise<T> {
    return this.request<T>('POST', url, data, config);
  }

  async put<T>(url: string, data?: any, config?: RequestConfig): Promise<T> {
    return this.request<T>('PUT', url, data, config);
  }

  async delete<T>(url: string, config?: RequestConfig): Promise<T> {
    return this.request<T>('DELETE', url, undefined, config);
  }
}

export const apiClient = new ApiClient(API_BASE_URL, API_TIMEOUT);
