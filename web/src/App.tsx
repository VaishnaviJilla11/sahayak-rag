import { useState } from 'react'
import type { FormEvent } from 'react'
import './index.css'

type Citation = {
  source: string
  section: string
  page: number
  chunk_id: string
}

type Answer = {
  answer: string
  citations: Citation[]
  abstained: boolean
  mode: string
}

const API = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8020'

const examples = [
  'What percentage is required for the merit scholarship?',
  'Which documents are needed to apply?',
  'How long do I have to appeal a rejection?',
]

function App() {
  const [question, setQuestion] = useState(examples[0])
  const [answer, setAnswer] = useState<Answer | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const response = await fetch(`${API}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
      if (!response.ok) throw new Error(`Request failed (${response.status})`)
      setAnswer(await response.json())
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="shell">
      <header>
        <div className="brand"><span className="brand-mark">S</span><b>Sahayak</b></div>
        <span className="mode">Offline evidence mode</span>
      </header>

      <section className="workspace">
        <aside>
          <p className="eyebrow">POLICY ASSISTANT</p>
          <h1>Get a grounded answer.</h1>
          <p className="intro">Search the loaded student policy documents and receive a short answer with exact citations.</p>
          <div className="examples">
            <p>Try a question</p>
            {examples.map((example) => (
              <button key={example} type="button" onClick={() => setQuestion(example)}>{example}</button>
            ))}
          </div>
        </aside>

        <section className="answer-panel">
          <form onSubmit={submit}>
            <label htmlFor="question">Your question</label>
            <textarea id="question" value={question} onChange={(event) => setQuestion(event.target.value)} rows={4} />
            <button className="submit" type="submit" disabled={loading || question.trim().length < 3}>
              {loading ? 'Searching evidence...' : 'Ask Sahayak'}
            </button>
          </form>

          {error && <div className="error">{error}</div>}
          {answer && (
            <article className="answer">
              <div className="answer-heading">
                <div><span className="status-dot" />Answer</div>
                <span>{answer.abstained ? 'Abstained' : 'Evidence found'}</span>
              </div>
              <p className="answer-text">{answer.answer}</p>
              {answer.citations.length > 0 && (
                <div className="citations">
                  <p>Sources</p>
                  {answer.citations.map((citation) => (
                    <div className="citation" key={citation.chunk_id}>
                      <span>{citation.chunk_id}</span>
                      <b>{citation.source}</b>
                      <small>{citation.section} · Page {citation.page}</small>
                    </div>
                  ))}
                </div>
              )}
            </article>
          )}
        </section>
      </section>
    </main>
  )
}

export default App
