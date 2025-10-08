import { NextRequest, NextResponse } from 'next/server'

// This is a proxy to the backend API for now
// In production, this would handle authentication and make authenticated requests to the backend

export async function GET(request: NextRequest) {
  try {
    // Get token from cookies or headers
    const authToken = request.cookies.get('authToken')?.value || 
                     request.headers.get('authorization')?.replace('Bearer ', '')
    
    if (!authToken) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }
    
    // Proxy request to backend
    const response = await fetch(`${process.env.BACKEND_URL || 'http://localhost:8000'}/api/projects`, {
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json',
      },
    })

    if (!response.ok) {
      return NextResponse.json({ error: 'Failed to fetch projects' }, { status: response.status })
    }

    const projects = await response.json()
    return NextResponse.json({ projects })
  } catch (error) {
    console.error('Error fetching projects:', error)
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 })
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    
    // Get token from cookies or headers
    const authToken = request.cookies.get('authToken')?.value || 
                     request.headers.get('authorization')?.replace('Bearer ', '')
    
    if (!authToken) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }
    
    // Create project via backend
    const response = await fetch(`${process.env.BACKEND_URL || 'http://localhost:8000'}/api/projects`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: body.name || 'Untitled Project',
        canvas_width: 1280,
        canvas_height: 720,
        layers: []
      }),
    })

    if (!response.ok) {
      return NextResponse.json({ error: 'Failed to create project' }, { status: response.status })
    }

    const project = await response.json()
    return NextResponse.json({ projectId: project.id })
  } catch (error) {
    console.error('Error creating project:', error)
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 })
  }
}