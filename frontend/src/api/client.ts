import { API_BASE_URL } from '../lib/constants'
import type {
  SimulationRequest,
  SimulationResponse,
  HealthResponse,
  ErrorResponse,
} from './types'

// Error codes for categorizing errors
export const ERROR_CODES = {
  NETWORK_ERROR: 'NETWORK_ERROR',
  SERVER_ERROR: 'SERVER_ERROR',
  RATE_LIMITED: 'RATE_LIMITED',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  LLM_ERROR: 'LLM_ERROR',
  TIMEOUT: 'TIMEOUT',
  UNKNOWN: 'UNKNOWN',
} as const

export type ErrorCode = (typeof ERROR_CODES)[keyof typeof ERROR_CODES]

// User-friendly error messages
export const ERROR_MESSAGES: Record<ErrorCode, string> = {
  NETWORK_ERROR: 'Unable to connect. Check your internet connection.',
  SERVER_ERROR: 'Server error. Please try again in a few minutes.',
  RATE_LIMITED: 'Too many requests. Please wait before trying again.',
  VALIDATION_ERROR: 'Invalid input. Please check your entries.',
  LLM_ERROR: 'AI service temporarily unavailable. Please try again.',
  TIMEOUT: 'Request timed out. The simulation may still be running.',
  UNKNOWN: 'An unexpected error occurred. Please try again.',
}

class ApiError extends Error {
  public readonly retryable: boolean

  constructor(
    message: string,
    public status: number,
    public code: ErrorCode = ERROR_CODES.UNKNOWN
  ) {
    super(message)
    this.name = 'ApiError'
    // Network errors, server errors, timeouts, and LLM errors are retryable
    const retryableCodes: ErrorCode[] = [
      ERROR_CODES.NETWORK_ERROR,
      ERROR_CODES.SERVER_ERROR,
      ERROR_CODES.TIMEOUT,
      ERROR_CODES.LLM_ERROR,
    ]
    this.retryable = retryableCodes.includes(code)
  }

  get userMessage(): string {
    return ERROR_MESSAGES[this.code]
  }
}

function categorizeError(status: number, errorCode?: string): ErrorCode {
  // Check for specific backend error codes
  if (errorCode) {
    if (errorCode.includes('LLM') || errorCode.includes('OPENROUTER')) {
      return ERROR_CODES.LLM_ERROR
    }
    if (errorCode.includes('VALIDATION')) {
      return ERROR_CODES.VALIDATION_ERROR
    }
  }

  // Categorize by HTTP status
  if (status === 0) return ERROR_CODES.NETWORK_ERROR
  if (status === 408) return ERROR_CODES.TIMEOUT
  if (status === 422) return ERROR_CODES.VALIDATION_ERROR
  if (status === 429) return ERROR_CODES.RATE_LIMITED
  if (status >= 500) return ERROR_CODES.SERVER_ERROR

  return ERROR_CODES.UNKNOWN
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error: ErrorResponse = await response.json().catch(() => ({
      detail: 'An unexpected error occurred',
    }))
    const code = categorizeError(response.status, error.error_code)
    throw new ApiError(error.detail, response.status, code)
  }
  return response.json()
}

// Retry configuration
interface RetryConfig {
  maxRetries?: number
  baseDelay?: number
  maxDelay?: number
}

async function fetchWithRetry<T>(
  fetchFn: () => Promise<Response>,
  config: RetryConfig = {}
): Promise<T> {
  const { maxRetries = 3, baseDelay = 1000, maxDelay = 10000 } = config

  let lastError: ApiError | null = null

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      const response = await fetchFn()
      return await handleResponse<T>(response)
    } catch (error) {
      if (error instanceof ApiError) {
        lastError = error
        // Only retry if error is retryable and we have attempts left
        if (!error.retryable || attempt === maxRetries) {
          throw error
        }
        // Exponential backoff with jitter
        const delay = Math.min(
          baseDelay * Math.pow(2, attempt) + Math.random() * 1000,
          maxDelay
        )
        await new Promise((resolve) => setTimeout(resolve, delay))
      } else if (error instanceof TypeError) {
        // Network error (fetch failed)
        lastError = new ApiError(
          'Network error',
          0,
          ERROR_CODES.NETWORK_ERROR
        )
        if (attempt === maxRetries) {
          throw lastError
        }
        const delay = Math.min(
          baseDelay * Math.pow(2, attempt) + Math.random() * 1000,
          maxDelay
        )
        await new Promise((resolve) => setTimeout(resolve, delay))
      } else {
        throw error
      }
    }
  }

  throw lastError || new ApiError('Unknown error', 0, ERROR_CODES.UNKNOWN)
}

export const api = {
  async runSimulation(request: SimulationRequest): Promise<SimulationResponse> {
    return fetchWithRetry<SimulationResponse>(() =>
      fetch(`${API_BASE_URL}/api/simulate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(request),
      })
    )
  },

  async healthCheck(): Promise<HealthResponse> {
    const response = await fetch(`${API_BASE_URL}/api/health`)
    return handleResponse<HealthResponse>(response)
  },
}

export { ApiError }
