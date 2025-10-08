export interface Transform {
  x: number
  y: number
  scaleX: number
  scaleY: number
  rotation: number
}

export type LayerVersionOrigin = 'import' | 'bg_remove' | 'edit' | 't2i' | 'text_rasterize'

// Fill types for text layers
export type Solid = string

export interface LinearGradient {
  type: 'linear'
  start: { x: number; y: number }
  end: { x: number; y: number }
  colorStops: Array<{ offset: number; color: string }>
}

export interface RadialGradient {
  type: 'radial'
  start: { x: number; y: number; radius: number }
  end: { x: number; y: number; radius: number }
  colorStops: Array<{ offset: number; color: string }>
}

// Text layer definition
export type TextLayer = Layer & {
  kind: 'text'
  text: string
  fontFamily: string
  fontWeight: number
  fill: Solid | LinearGradient | RadialGradient
  stroke?: { color: string; width: number; join: 'miter' | 'round' | 'bevel' }
  shadow?: { color: string; blur: number; offsetX: number; offsetY: number; opacity: number }
  letterSpacing?: number
  lineHeight?: number
  align?: 'left' | 'center' | 'right'
}

export interface LayerVersion {
  id: string
  parentId?: string
  origin: LayerVersionOrigin
  src: string
  prompt?: string
  model?: string
  seed?: number
  params?: Record<string, any>
  thumb?: string
  created_at: string
  // Metadata for text layers that have been rasterized
  originalTextMetadata?: {
    // Original text bounds as rendered on canvas
    textBounds: {
      width: number
      height: number
      x: number
      y: number
    }
    // Rasterized image dimensions (tight bounding box)
    rasterBounds: {
      width: number
      height: number
    }
    // Scale factor to convert from raster to original size
    scaleFactor: {
      x: number
      y: number
    }
  }
}

export interface Layer {
  id: string
  name: string
  type: 'raster' | 'text'
  visible: boolean
  locked: boolean
  transform: Transform
  data: Record<string, any>
  versions: LayerVersion[]
  activeVersionId: string
}

export interface Project {
  id: string
  name: string
  canvas_width: number
  canvas_height: number
  layers: Layer[]
  created_at: string
  updated_at: string
}

export interface CanvasSize {
  width: number
  height: number
}

export interface ApiError {
  error: string
  detail?: string
}

export type JobStatus = 'queued' | 'in_progress' | 'completed' | 'failed'

export interface Job {
  id: string
  type: 'background-removal' | 'text-to-image' | 'layer-edit' | 'multi-layer-edit'
  status: JobStatus
  layerId: string | null // null for multi-layer jobs
  input_data: {
    image_url?: string
    prompt?: string
    layers?: { id: string; imageUrl: string }[]
  }
  result?: Record<string, any> | null
  error?: string | null
  created_at: string
  updated_at: string
}

export interface SomeActionRequest {
  param1: string
}

export interface SomeActionResponse {
  id: string
  type: string
  status: JobStatus
  input_data: Record<string, any>
  result_data?: Record<string, any> | null
  error_message?: string | null
  created_at: string
  updated_at: string
}

export interface JobStatusResponse {
  id: string
  type: string
  status: JobStatus
  input_data: Record<string, any>
  result_data?: Record<string, any> | null
  error_message?: string | null
  created_at: string
  updated_at: string
}

export interface User {
  id: string
  email: string
  name: string
  created_at: string
}

export interface CreditsResponse {
  remaining_credits: number
}

export interface PaymentLinkRequest {
  offer_name: '100_credits' | '250_credits' | '1000_credits' | 'test_credits'
  currency: 'USD' | 'EUR' | 'RUB'
}

export interface PaymentLinkResponse {
  payment_url: string
}

