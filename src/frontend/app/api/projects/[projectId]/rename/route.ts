import { NextRequest, NextResponse } from 'next/server'

export async function PATCH(
  request: NextRequest,
  { params }: { params: { projectId: string } }
) {
  try {
    const body = await request.json()
    
    // Get token from cookies or headers
    const authToken = request.cookies.get('authToken')?.value || 
                     request.headers.get('authorization')?.replace('Bearer ', '')
    
    if (!authToken) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }
    
    // Proxy request to backend
    const response = await fetch(`${process.env.BACKEND_URL || 'http://localhost:8000'}/api/projects/${params.projectId}/rename`, {
      method: 'PATCH',
      headers: {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ name: body.name }),
    })

    if (!response.ok) {
      return NextResponse.json({ error: 'Failed to rename project' }, { status: response.status })
    }

    const project = await response.json()
    return NextResponse.json(project)
  } catch (error) {
    console.error('Error renaming project:', error)
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 })
  }
}