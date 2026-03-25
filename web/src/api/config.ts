import { apiFetch } from './client'
import type { Config } from '../types/api'

export const fetchConfig = () => apiFetch<Config>('/config')
