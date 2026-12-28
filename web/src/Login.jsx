import { useState } from 'react'
import { login, register } from './api'

export default function Login({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [agreed, setAgreed] = useState(false)
  const [message, setMessage] = useState('')

  async function run(isNew) {
    try {
      if (isNew) {
        if (!agreed) return setMessage('Tick the box to sign up')
        await register(email, password)
      }
      await login(email, password)
      onLogin()
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <section>
      <h2>Log in to report</h2>
      <input type="email" placeholder="Email" value={email}
        onChange={(e) => setEmail(e.target.value)} />
      <input type="password" placeholder="Password (10+ characters)" value={password}
        onChange={(e) => setPassword(e.target.value)} />
      <label>
        <input type="checkbox" checked={agreed}
          onChange={(e) => setAgreed(e.target.checked)} />
        I am 18 or older and agree to my email and reports being stored
      </label>
      <button onClick={() => run(false)}>Log in</button>
      <button onClick={() => run(true)}>Sign up</button>
      <p>{message}</p>
    </section>
  )
}