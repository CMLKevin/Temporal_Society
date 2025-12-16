import { useMutation, useQuery } from '@tanstack/react-query'
import { api, ApiError } from './client'
import type { SimulationRequest, SimulationResponse, HealthResponse } from './types'

export function useSimulation() {
  return useMutation<SimulationResponse, ApiError, SimulationRequest>({
    mutationFn: (request) => api.runSimulation(request),
  })
}

export function useHealthCheck() {
  return useQuery<HealthResponse, ApiError>({
    queryKey: ['health'],
    queryFn: () => api.healthCheck(),
    refetchInterval: 30000,
    staleTime: 10000,
    retry: false,
  })
}
