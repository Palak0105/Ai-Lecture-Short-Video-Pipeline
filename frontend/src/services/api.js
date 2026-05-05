const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000'

export function assetUrl(jobId, relPath) {
  if (!relPath) return null
  const clean = String(relPath).replace(/^\/+/, '')
  return `${API_BASE_URL}/api/assets/${jobId}/${clean}`
}

export async function health() {
  const r = await fetch(`${API_BASE_URL}/api/health`)
  if (!r.ok) throw new Error(await r.text())
  return r.json()
}

export async function createJob(videoFile, { onUploadProgress } = {}) {
  const form = new FormData()
  form.append('video', videoFile)

  // XHR to get upload progress
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', `${API_BASE_URL}/api/jobs`)
    xhr.onload = () => {
      try {
        const data = JSON.parse(xhr.responseText)
        if (xhr.status >= 400) reject(new Error(data?.error || xhr.responseText))
        else resolve(data)
      } catch (e) {
        reject(e)
      }
    }
    xhr.onerror = () => reject(new Error('Network error'))
    if (xhr.upload && onUploadProgress) {
      xhr.upload.onprogress = (evt) => {
        if (!evt.lengthComputable) return
        onUploadProgress(evt.loaded / evt.total)
      }
    }
    xhr.send(form)
  })
}

export async function getJob(jobId) {
  const r = await fetch(`${API_BASE_URL}/api/jobs/${jobId}`)
  const data = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(data?.error || 'Failed to fetch job')
  return data
}

