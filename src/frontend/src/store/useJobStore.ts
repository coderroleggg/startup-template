import { create } from 'zustand'
import type { Job } from '../types'

interface JobStore {
  jobs: Job[]
  activeJobs: Record<string, string> // layerId -> jobId mapping
  
  addJob: (job: Job) => void
  updateJob: (jobId: string, updates: Partial<Job>) => void
  removeJob: (jobId: string) => void
  getJobByLayerId: (layerId: string) => Job | null
  getJobById: (jobId: string) => Job | null
  isLayerProcessing: (layerId: string) => boolean
  clearCompletedJobs: () => void
}

export const useJobStore = create<JobStore>((set, get) => ({
  jobs: [],
  activeJobs: {},
  
  addJob: (job) => {
    set((state) => ({
      jobs: [...state.jobs, job],
      activeJobs: job.layerId ? {
        ...state.activeJobs,
        [job.layerId]: job.id
      } : state.activeJobs
    }))
  },
  
  updateJob: (jobId, updates) => {
    set((state) => {
      const updatedJobs = state.jobs.map(job =>
        job.id === jobId ? { ...job, ...updates } : job
      )
      
      // If job is completed or failed, remove from activeJobs
      const updatedActiveJobs = { ...state.activeJobs }
      if (updates.status === 'completed' || updates.status === 'failed') {
        const job = state.jobs.find(j => j.id === jobId)
        if (job && job.layerId) {
          delete updatedActiveJobs[job.layerId]
        }
      }
      
      return {
        jobs: updatedJobs,
        activeJobs: updatedActiveJobs
      }
    })
  },
  
  removeJob: (jobId) => {
    set((state) => {
      const job = state.jobs.find(j => j.id === jobId)
      const updatedActiveJobs = { ...state.activeJobs }
      
      if (job && job.layerId) {
        delete updatedActiveJobs[job.layerId]
      }
      
      return {
        jobs: state.jobs.filter(j => j.id !== jobId),
        activeJobs: updatedActiveJobs
      }
    })
  },
  
  getJobByLayerId: (layerId) => {
    const state = get()
    const jobId = state.activeJobs[layerId]
    return jobId ? state.jobs.find(job => job.id === jobId) || null : null
  },
  
  getJobById: (jobId) => {
    return get().jobs.find(job => job.id === jobId) || null
  },
  
  isLayerProcessing: (layerId) => {
    const job = get().getJobByLayerId(layerId)
    return job ? job.status === 'queued' || job.status === 'in_progress' : false
  },
  
  clearCompletedJobs: () => {
    set((state) => ({
      jobs: state.jobs.filter(job => job.status === 'queued' || job.status === 'in_progress')
    }))
  }
}))
