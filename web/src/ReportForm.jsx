import { useState } from 'react'
import { createIssue, uploadPhoto } from './api'

export default function ReportForm({ spot }) {
  const [category, setCategory] = useState('garbage')
  const [description, setDescription] = useState('')
  const [file, setFile] = useState(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit() {
    if (!spot) return setMessage('Tap the map to mark the spot')
    setBusy(true)
    try {
      const issue = await createIssue({ category, description, ...spot })
      if (file) await uploadPhoto(issue.id, file)
      setDescription('')
      setMessage('Sent. It appears after a moderator approves it.')
    } catch (err) {
      setMessage(err.message)
    }
    setBusy(false)
  }

  return (
    <section>
      <h2>Report a problem</h2>
      <select value={category} onChange={(e) => setCategory(e.target.value)}>
        {['garbage', 'pothole', 'streetlight', 'drain', 'other'].map((c) => (
          <option key={c}>{c}</option>
        ))}
      </select>
      <textarea placeholder="What is wrong?" value={description}
        onChange={(e) => setDescription(e.target.value)} />
      <input type="file" accept="image/jpeg,image/png"
        onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={submit} disabled={busy}>Send report</button>
      <p>{message}</p>
    </section>
  )
}