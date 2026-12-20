import { useState, useEffect, useRef, useSyncExternalStore } from 'react';
import MagicShowcaseCard from '../MagicShowcaseCard.jsx';
import { CONTACT } from '../../content/site.js';
import { emit } from '../../world/bridge.js';
import { ChapterHead } from '../Chapter.jsx';

const noop = () => () => {};

/* The address copies in one press, for a visitor whose mail app is not the one mailto opens. The
   icon turns into a tick (two icons in one cell, crossfading through a blur), the button gives one
   ring, and a status line says so; it turns back after a moment. Script only: the server render has
   no button, so without JavaScript the row is the plain link it was. */
function CopyAddress({ address }) {
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  const [state, setState] = useState('idle');                          // idle | copied | failed
  const timer = useRef(0);
  useEffect(() => () => clearTimeout(timer.current), []);
  if (!hydrated) return null;
  const copy = async () => {
    let ok = false;
    try { await navigator.clipboard.writeText(address); ok = true; } catch { ok = false; }
    clearTimeout(timer.current);
    setState(ok ? 'copied' : 'failed');
    timer.current = setTimeout(() => setState('idle'), ok ? 1800 : 3200);
  };
  return (
    <>
      <button type="button" className="fact-copy" data-state={state} onClick={copy}
        aria-label={state === 'copied' ? 'Address copied' : `Copy ${address}`}>
        <span className="fact-copy-icons" aria-hidden="true">
          <svg className="i-copy" viewBox="0 0 16 16"><rect x="5.5" y="5.5" width="8" height="8" /><path d="M10.5 3.5v-1h-8v8h1" /></svg>
          <svg className="i-done" viewBox="0 0 16 16"><path d="M3 8.5 6.5 12 13 4.5" /></svg>
        </span>
        <span className="fact-copy-label" aria-hidden="true">{state === 'copied' ? 'Copied' : 'Copy'}</span>
      </button>
      <span className="theme-switch-sr" role="status">
        {state === 'copied' ? 'Address copied' : state === 'failed' ? 'Copy did not work here; the address is the link beside it.' : ''}
      </span>
    </>
  );
}

export function Contact() {
  const [sent, setSent] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ name:'', email:'', msg:'' });
  const formRef = useRef(null);
  const sentRef = useRef(null);
  // The button that had focus is gone once the message is sent: the confirmation takes it.
  useEffect(() => { if (sent) sentRef.current?.focus({ preventScroll: true }); }, [sent]);
  // The room's letter on the writing table follows the form as it is typed (stations/contact.js);
  // the words go nowhere but the bridge, and with no room the bridge only keeps them.
  useEffect(() => { emit('contact', { name: form.name, email: form.email, msg: form.msg }); }, [form]);
  const submit = async (e) => {
    e.preventDefault();
    if (sending || !(form.name && form.email && form.msg)) return;
    setSending(true);
    setError('');
    try {
      const res = await fetch('https://formspree.io/f/xldjwezk', {
        method: 'POST',
        headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: form.name, email: form.email, message: form.msg }),
      });
      if (res.ok) {
        const f = formRef.current;                                     // null when the visitor has left the page meanwhile
        if (f) f.style.minHeight = f.offsetHeight + 'px';              // the page below keeps its place
        setSent(true);
        emit('contact', { sent: true });
      }
      else setError(CONTACT.errors.failed);
    } catch {
      setError(CONTACT.errors.network);
    } finally {
      setSending(false);
    }
  };
  return (
    <section className="contact" id="contact">
      <div className="wrap">
        <div className="contact-grid">
          <div>
            <ChapterHead id="contact">{CONTACT.headline.before}<em>{CONTACT.headline.pivot}</em></ChapterHead>
            <p className="dim reveal contact-lede" data-delay="1">
              {CONTACT.lede}
            </p>
            <div className="fact-list reveal" data-delay="2" style={{ marginTop: 0 }}>
              {CONTACT.facts.map(f => (
                <div className="fact" key={f.k}>
                  <span>{f.k}</span>
                  {f.href.startsWith('mailto:')
                    ? <a href={f.href}>{f.v}</a>
                    : <a href={f.href} target="_blank" rel="noopener noreferrer">{f.v}</a>}
                  {f.href.startsWith('mailto:') && <CopyAddress address={f.href.slice(7).split('?')[0]} />}
                </div>
              ))}
            </div>
          </div>
          {/* Signature card — sits between the text block and the form. */}
          <div className="contact-card-slot">
            <MagicShowcaseCard compact />
          </div>
          <form
            ref={formRef}
            className="contact-form reveal"
            data-delay="2"
            onSubmit={submit}
            onFocus={() => emit('contact', { focus: true })}
            onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) emit('contact', { focus: false }); }}
          >
            {!sent ? (
              <>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-name">{CONTACT.form.name.label}</label>
                  <input
                    id="contact-name"
                    name="name"
                    autoComplete="name"
                    value={form.name}
                    onChange={e=>setForm({...form, name:e.target.value})}
                    placeholder={CONTACT.form.name.placeholder}
                    required
                  />
                </div>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-email">{CONTACT.form.email.label}</label>
                  <input
                    id="contact-email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={form.email}
                    onChange={e=>setForm({...form, email:e.target.value})}
                    placeholder={CONTACT.form.email.placeholder}
                    required
                  />
                </div>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-message">{CONTACT.form.message.label}</label>
                  <textarea
                    id="contact-message"
                    name="message"
                    autoComplete="off"
                    value={form.msg}
                    onChange={e=>setForm({...form, msg:e.target.value})}
                    placeholder={CONTACT.form.message.placeholder}
                    required
                  />
                </div>
                {/* One button throughout: its fill folds into the bar and back (effects.css). */}
                <button className="btn btn-primary btn-send mono" type="submit" aria-disabled={sending}>
                  <span className="send-fill" aria-hidden="true" />
                  <span className="send-run" aria-hidden="true" />
                  <span className="send-label">{CONTACT.form.send + ' '}<span className="arrow" aria-hidden="true">→</span></span>
                </button>
                {sending && <div className="theme-switch-sr" role="progressbar" aria-label={CONTACT.form.sending} />}
                <div className="contact-error" role="status" aria-live="polite" aria-atomic="true">
                  {error}
                </div>
              </>
            ) : (
              <div className="contact-sent" ref={sentRef} tabIndex={-1} role="status">
                <div className="sent-mark" aria-hidden="true">
                  <svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="21" pathLength="1" /><path d="M15 24.5 21.5 31 33.5 18" pathLength="1" /></svg>
                </div>
                <div className="contact-success-title">{CONTACT.sent.title}</div>
                <div className="dim">{CONTACT.sent.body}</div>
              </div>
            )}
          </form>
        </div>
        <footer className="footer">
          <div>{CONTACT.footer}</div>
        </footer>
      </div>
    </section>
  );
}
