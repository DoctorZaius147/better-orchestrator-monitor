import { apiFetch } from './client'
import type { Folder } from '../types/api'

export const fetchFolders = () => apiFetch<Folder[]>('/folders')
