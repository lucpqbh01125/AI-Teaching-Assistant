const DEBOUNCE_MS = 2500

export function useNotificationAudio() {
  let ctx = null
  let lastPlayedAt = 0

  function getCtx() {
    if (ctx && ctx.state !== 'closed') {
      return ctx
    }
    if (typeof window === 'undefined') {
      return null
    }
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext
      ctx = AudioCtx ? new AudioCtx() : null
    } catch {
      ctx = null
    }
    return ctx
  }

  function synthesize(audioCtx) {
    const t = audioCtx.currentTime

    function note(freq, startOffset, volume, duration) {
      const osc = audioCtx.createOscillator()
      const gain = audioCtx.createGain()
      osc.connect(gain)
      gain.connect(audioCtx.destination)
      osc.type = 'sine'
      osc.frequency.setValueAtTime(freq, t + startOffset)
      gain.gain.setValueAtTime(0, t + startOffset)
      gain.gain.linearRampToValueAtTime(volume, t + startOffset + 0.01)
      gain.gain.exponentialRampToValueAtTime(0.0001, t + startOffset + duration)
      osc.start(t + startOffset)
      osc.stop(t + startOffset + duration + 0.05)
    }

    note(880, 0, 0.22, 0.18)
    note(1100, 0.1, 0.18, 0.28)
  }

  async function play() {
    const now = Date.now()
    if (now - lastPlayedAt < DEBOUNCE_MS) {
      return
    }
    lastPlayedAt = now

    const audioCtx = getCtx()
    if (!audioCtx) {
      return
    }

    try {
      if (audioCtx.state === 'suspended') {
        await audioCtx.resume()
      }
      if (audioCtx.state === 'running') {
        synthesize(audioCtx)
      }
    } catch {
      // Autoplay policies may block sound prior to user gesture
    }
  }

  function destroy() {
    if (ctx && ctx.state !== 'closed') {
      ctx.close().catch(() => {})
    }
    ctx = null
  }

  return { play, destroy }
}
