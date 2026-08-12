import React, { useEffect, useMemo, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { api } from './api'
import './styles.css'


// ── Animation Utilities ────────────────────────────────────────────────────

// ── 3D Parallax scroll hook ──────────────────────────────────────────────────
function useParallax() {
  useEffect(() => {
    const layers = document.querySelectorAll('[data-depth]')
    const onScroll = () => {
      const scrollY = window.scrollY
      layers.forEach(el => {
        const depth = parseFloat(el.dataset.depth || 0)
        el.style.transform = `translateY(${scrollY * depth}px) translateZ(0)`
      })
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])
}

// ── 3D Scene wrapper — adds perspective to the whole page ───────────────────
function Scene3D({ children }) {
  return <div className="scene-3d">{children}</div>
}

// ── 3D Floating shape ───────────────────────────────────────────────────────
function FloatingShape({ shape = 'cube', colour = '#8b5cf6', size = 60, style = {}, className = '' }) {
  const shapes = {
    cube: (
      <div className="shape-3d shape-cube" style={{ '--s': `${size}px`, '--c': colour, ...style }}>
        <div className="face face-front"/>
        <div className="face face-back"/>
        <div className="face face-left"/>
        <div className="face face-right"/>
        <div className="face face-top"/>
        <div className="face face-bottom"/>
      </div>
    ),
    sphere: (
      <div className="shape-3d shape-sphere" style={{ '--s': `${size}px`, '--c': colour, ...style }} />
    ),
    ring: (
      <div className="shape-3d shape-ring" style={{ '--s': `${size}px`, '--c': colour, ...style }} />
    ),
    pyramid: (
      <div className="shape-3d shape-pyramid" style={{ '--s': `${size}px`, '--c': colour, ...style }}>
        <div className="py-face py-base"/>
        <div className="py-face py-left"/>
        <div className="py-face py-right"/>
        <div className="py-face py-front"/>
        <div className="py-face py-back"/>
      </div>
    ),
  }
  return <div className={`floating-shape-wrap ${className}`}>{shapes[shape]}</div>
}

function ScrollProgressBar() {
  const [width, setWidth] = useState(0)
  useEffect(() => {
    const onScroll = () => {
      const el = document.documentElement
      const scrolled = el.scrollTop / (el.scrollHeight - el.clientHeight)
      setWidth(Math.round(scrolled * 100))
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])
  return <div className="scroll-progress-bar" style={{ width: `${width}%` }} aria-hidden="true" />
}

// Cursor glow — follows mouse on public pages
function useCursorGlow() {
  useEffect(() => {
    const glow = document.createElement('div')
    glow.className = 'cursor-glow'
    document.body.appendChild(glow)
    let raf
    const move = (e) => {
      raf = requestAnimationFrame(() => {
        glow.style.transform = `translate(${e.clientX - 200}px, ${e.clientY - 200}px)`
      })
    }
    window.addEventListener('mousemove', move, { passive: true })
    return () => {
      window.removeEventListener('mousemove', move)
      cancelAnimationFrame(raf)
      glow.remove()
    }
  }, [])
}

// Split h1 text into animated spans
function SplitHeading({ children, className = '' }) {
  const text = typeof children === 'string' ? children : null
  if (!text) return <h1 className={className}>{children}</h1>
  return (
    <h1 className={`split-heading ${className}`} aria-label={text}>
      {text.split('').map((ch, i) => (
        <span key={i} className="split-char" style={{ animationDelay: `${i * 28}ms` }} aria-hidden="true">
          {ch === ' ' ? '\u00a0' : ch}
        </span>
      ))}
    </h1>
  )
}

// Magnetic button — slight pull toward cursor
function MagneticBtn({ children, className = '', onClick, ...props }) {
  const ref = useRef(null)
  function handleMove(e) {
    const btn = ref.current
    if (!btn) return
    const rect = btn.getBoundingClientRect()
    const cx = rect.left + rect.width / 2
    const cy = rect.top + rect.height / 2
    const dx = (e.clientX - cx) * 0.25
    const dy = (e.clientY - cy) * 0.25
    btn.style.transform = `translate(${dx}px, ${dy}px) scale(1.04)`
  }
  function handleLeave() {
    if (ref.current) ref.current.style.transform = ''
  }
  return (
    <button
      ref={ref}
      className={`magnetic-btn ${className}`}
      onClick={onClick}
      onMouseMove={handleMove}
      onMouseLeave={handleLeave}
      {...props}
    >
      {children}
    </button>
  )
}

// Tilt card — 3D perspective on hover
function TiltCard({ children, className = '', ...props }) {
  const ref = useRef(null)
  function handleMove(e) {
    const el = ref.current
    if (!el) return
    const rect = el.getBoundingClientRect()
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 14
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * -14
    el.style.transform = `perspective(800px) rotateY(${x}deg) rotateX(${y}deg) translateZ(8px)`
    el.style.transition = 'transform 0.1s ease'
  }
  function handleLeave() {
    if (ref.current) {
      ref.current.style.transform = ''
      ref.current.style.transition = 'transform 0.5s cubic-bezier(.22,1,.36,1)'
    }
  }
  return (
    <div ref={ref} className={`tilt-card ${className}`} onMouseMove={handleMove} onMouseLeave={handleLeave} {...props}>
      {children}
    </div>
  )
}

// Particle canvas background
function ParticlesBg({ count = 38, theme }) {
  const canvasRef = useRef(null)
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    let w = canvas.parentElement?.offsetWidth || window.innerWidth
    let h = canvas.parentElement?.offsetHeight || window.innerHeight
    canvas.width = w; canvas.height = h
    const isDark = theme === 'dark'
    const colour = isDark ? 'rgba(196,181,253,' : 'rgba(109,40,217,'

    const particles = Array.from({ length: count }, () => ({
      x: Math.random() * w, y: Math.random() * h,
      r: Math.random() * 2 + 0.5,
      vx: (Math.random() - 0.5) * 0.35,
      vy: (Math.random() - 0.5) * 0.35,
      o: Math.random() * 0.5 + 0.1,
    }))

    let animId
    function draw() {
      ctx.clearRect(0, 0, w, h)
      particles.forEach(p => {
        p.x += p.vx; p.y += p.vy
        if (p.x < 0) p.x = w; if (p.x > w) p.x = 0
        if (p.y < 0) p.y = h; if (p.y > h) p.y = 0
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
        ctx.fillStyle = `${colour}${p.o})`
        ctx.fill()
      })
      // draw connecting lines between close particles
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x
          const dy = particles[i].y - particles[j].y
          const dist = Math.sqrt(dx * dx + dy * dy)
          if (dist < 120) {
            ctx.beginPath()
            ctx.moveTo(particles[i].x, particles[i].y)
            ctx.lineTo(particles[j].x, particles[j].y)
            ctx.strokeStyle = `${colour}${(1 - dist / 120) * 0.15})`
            ctx.lineWidth = 0.5
            ctx.stroke()
          }
        }
      }
      animId = requestAnimationFrame(draw)
    }
    draw()
    const onResize = () => {
      w = canvas.parentElement?.offsetWidth || window.innerWidth
      h = canvas.parentElement?.offsetHeight || window.innerHeight
      canvas.width = w; canvas.height = h
    }
    window.addEventListener('resize', onResize, { passive: true })
    return () => { cancelAnimationFrame(animId); window.removeEventListener('resize', onResize) }
  }, [theme])
  return <canvas ref={canvasRef} className="particles-bg" aria-hidden="true" />
}

// ─────────────────────────────────────────────────────────────────────────────

function useInView(options = {}) {
  const ref = useRef(null)
  const [visible, setVisible] = useState(false)
  useEffect(() => {
    if (!ref.current) return
    const obs = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setVisible(true); obs.disconnect() }
    }, { threshold: 0.12, ...options })
    obs.observe(ref.current)
    return () => obs.disconnect()
  }, [])
  return [ref, visible]
}

function AnimatedSection({ children, className = '', delay = 0, style = {} }) {
  const [ref, visible] = useInView()
  return (
    <div
      ref={ref}
      className={`anim-section ${visible ? 'anim-visible' : ''} ${className}`}
      style={{ transitionDelay: delay ? `${delay}ms` : undefined, ...style }}
    >
      {children}
    </div>
  )
}
// ─────────────────────────────────────────────────────────────────────────────

const CONTENT_TYPES = [
  { id: 'presentation', label: 'Presentation', icon: '▤', detail: 'Slides that tell a story' },
  { id: 'document', label: 'Document', icon: '▥', detail: 'Reports, guides and briefs' },
  { id: 'webpage', label: 'Web page', icon: '⌘', detail: 'Conversion-ready landing pages' },
  { id: 'social', label: 'Social post', icon: '◫', detail: 'Shareable social carousels' },
  { id: 'graphic', label: 'Graphic', icon: '✦', detail: 'Visual explainers and posters' },
]

const TYPE_CONFIG = {
  presentation: { countKey: 'slideCount', countLabel: 'Slides', count: 10, secondaryKey: 'style', secondaryLabel: 'Visual style', options: ['Modern', 'Classic', 'Minimal'] },
  document: { countKey: 'sectionCount', countLabel: 'Sections', count: 5, secondaryKey: 'format', secondaryLabel: 'Format', options: ['Article', 'Report', 'Guide'] },
  webpage: { countKey: 'sectionCount', countLabel: 'Sections', count: 5, secondaryKey: 'tone', secondaryLabel: 'Tone', options: ['Confident', 'Warm', 'Playful'] },
  social: { countKey: 'slideCount', countLabel: 'Cards', count: 5, secondaryKey: 'size', secondaryLabel: 'Format', options: ['Square 1:1', 'Portrait 4:5', 'Stories 9:16'] },
  graphic: { countKey: 'imageCount', countLabel: 'Images', count: 1, secondaryKey: 'designType', secondaryLabel: 'Design type', options: ['Infographic', 'Poster', 'Diagram'] },
}

const sampleProjects = [
  { id: 'draft-1', title: 'The future of work',        type: 'Presentation', time: 'Today',     colour: 'violet' },
  { id: 'draft-2', title: 'Q2 product narrative',      type: 'Document',     time: 'Yesterday', colour: 'peach'  },
  { id: 'draft-3', title: 'Sustainable habits',        type: 'Social post',  time: 'Jul 28',    colour: 'mint'   },
  { id: 'draft-4', title: 'Investor pitch deck',       type: 'Presentation', time: 'Jul 25',    colour: 'violet' },
  { id: 'draft-5', title: 'Brand guidelines 2026',     type: 'Document',     time: 'Jul 22',    colour: 'peach'  },
  { id: 'draft-6', title: 'Product launch carousel',   type: 'Social post',  time: 'Jul 20',    colour: 'mint'   },
  { id: 'draft-7', title: 'Team strategy overview',    type: 'Presentation', time: 'Jul 18',    colour: 'violet' },
  { id: 'draft-8', title: 'Campaign infographic',      type: 'Graphic',      time: 'Jul 15',    colour: 'peach'  },
  { id: 'draft-9', title: 'Launch landing page',       type: 'Web page',     time: 'Jul 12',    colour: 'mint'   },
  { id: 'draft-10', title: 'Weekly thought leadership', type: 'Social post',  time: 'Jul 10',    colour: 'violet' },
  { id: 'draft-11', title: 'Q3 research report',        type: 'Document',     time: 'Jul 8',     colour: 'peach'  },
  { id: 'draft-12', title: 'Event poster 2026',         type: 'Graphic',      time: 'Jul 5',     colour: 'mint'   },
]

const PRODUCT_PAGES = {
  presentations: { label: 'Presentations', kicker: 'AI PRESENTATIONS', title: <>Present ideas that<br />people remember.</>, description: 'Go from a rough thought to a compelling, on-brand deck in minutes. Atelier makes every slide easy to shape, share, and own.', action: 'Create a presentation', stat: 'Clear stories, slide by slide.', hue: 'violet', examples: ['Investor story', 'Team strategy', 'Big idea'] },
  websites: { label: 'Websites', kicker: 'AI WEBSITES', title: <>Turn your ideas into<br />beautiful websites.</>, description: 'Describe your idea or bring your content. Atelier turns it into a polished, responsive site that is ready to make an impression.', action: 'Create a website', stat: 'Publish your next great idea.', hue: 'sky', examples: ['Conference site', 'Personal portfolio', 'Business launch'] },
  social: { label: 'Social Media', kicker: 'AI SOCIAL CONTENT', title: <>Make every post<br />worth stopping for.</>, description: 'Create scroll-stopping carousels and social stories with a visual system that stays unmistakably on brand.', action: 'Create social content', stat: 'One idea, a whole campaign.', hue: 'coral', examples: ['Product launch', 'Thought leadership', 'Weekly roundup'] },
  documents: { label: 'Documents', kicker: 'AI DOCUMENTS', title: <>From blank page to<br />beautifully clear.</>, description: 'Turn your thinking into documents that are structured, polished, and genuinely pleasant to read.', action: 'Create a document', stat: 'Clarity you can share.', hue: 'sand', examples: ['Project brief', 'Research report', 'Client proposal'] },
  graphics: { label: 'Graphics', kicker: 'AI GRAPHICS', title: <>A visual for every<br />good idea.</>, description: 'Create explainers, diagrams, and polished graphics that make complex ideas instantly easier to understand.', action: 'Create a graphic', stat: 'Ideas, made visible.', hue: 'mint', examples: ['Infographic', 'Process diagram', 'Event poster'] },
}

function Icon({ children, className = '' }) { return <span className={`icon ${className}`}>{children}</span> }

function NavLogo() {
  return (
    <button className="nav-logo" onClick={() => { window.location.hash = '' }} aria-label="Atelier home">
      <span className="nav-logo-icon" aria-hidden="true">
        <svg viewBox="0 0 36 36" fill="none">
          <circle cx="18" cy="18" r="17" stroke="currentColor" strokeWidth="2"/>
          <circle cx="18" cy="18" r="8" stroke="currentColor" strokeWidth="2"/>
          <circle cx="18" cy="18" r="2.5" fill="currentColor"/>
          <line x1="18" y1="1" x2="18" y2="10" stroke="currentColor" strokeWidth="2"/>
          <line x1="18" y1="26" x2="18" y2="35" stroke="currentColor" strokeWidth="2"/>
          <line x1="1" y1="18" x2="10" y2="18" stroke="currentColor" strokeWidth="2"/>
          <line x1="26" y1="18" x2="35" y2="18" stroke="currentColor" strokeWidth="2"/>
        </svg>
      </span>
      <span className="nav-logo-name">Atelier</span>
    </button>
  )
}

const NAV_PRODUCTS = [
  { id: 'presentations', label: 'Presentations', icon: '▤', detail: 'Slides that tell a story', hue: 'violet' },
  { id: 'websites',      label: 'Web pages',     icon: '⌁', detail: 'Conversion-ready landing pages', hue: 'sky' },
  { id: 'documents',     label: 'Documents',     icon: '▥', detail: 'Reports, guides and briefs', hue: 'sand' },
  { id: 'social',        label: 'Social posts',  icon: '◫', detail: 'Shareable social carousels', hue: 'coral' },
  { id: 'graphics',      label: 'Graphics',      icon: '✦', detail: 'Visual explainers and posters', hue: 'mint' },
]

function Navbar({ theme, setTheme }) {
  const [productsOpen, setProductsOpen] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10)
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  function navigate(hash) {
    setProductsOpen(false)
    setMenuOpen(false)
    window.location.hash = hash
  }

  return (
    <header className={`navbar${scrolled ? ' navbar-scrolled' : ''}`}>
      <div className="navbar-bar">

        {/* Left: Logo */}
        <NavLogo />

        {/* Center: nav links — hidden on tablet/phone via CSS */}
        <nav className="navbar-center-links" aria-label="Main navigation">
          <button className="navbar-desktop-link" onClick={() => navigate('')}>Home</button>
          <button className="navbar-desktop-link" onClick={() => navigate('about')}>About Us</button>

          <div className="navbar-products-wrap">
            <button
              className={`navbar-desktop-link ${productsOpen ? 'active' : ''}`}
              onClick={() => setProductsOpen(v => !v)}
              aria-expanded={productsOpen}
            >
              Products <span className="navbar-chevron">{productsOpen ? '⌃' : '⌄'}</span>
            </button>
            {productsOpen && (
              <>
                <div className="navbar-backdrop" onClick={() => setProductsOpen(false)} />
                <div className="navbar-products-dropdown" role="menu">
                  {NAV_PRODUCTS.map(({ id, label, icon, detail, hue }) => (
                    <button key={id} role="menuitem" className="navbar-product-item" onClick={() => navigate(`product/${id}`)}>
                      <span className={`navbar-product-icon hue-${hue}`}>{icon}</span>
                      <span className="navbar-product-text">
                        <b>{label}</b>
                        <small>{detail}</small>
                      </span>
                      <span className="navbar-product-arrow">→</span>
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>

          <button className="navbar-desktop-link" onClick={() => navigate('pricing')}>Pricing</button>
          <button className="navbar-desktop-link" onClick={() => navigate('login')}>Log in</button>
        </nav>

        {/* Right: CTA + hamburger (hamburger always visible on all sizes) */}
        <div className="navbar-bar-right">
          {setTheme && (
            <button
              className="navbar-theme-toggle"
              onClick={() => setTheme(t => t === 'dark' ? 'light' : 'dark')}
              title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
              aria-label="Toggle theme"
            >
              {theme === 'dark' ? '☀' : '☾'}
            </button>
          )}
          <button className="navbar-cta" onClick={() => navigate('login')}>Start for free</button>
          <button
            className="navbar-toggle"
            onClick={() => { setMenuOpen(v => !v); setProductsOpen(false) }}
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={menuOpen}
          >
            {menuOpen ? '✕' : '☰'}
          </button>
        </div>
      </div>

      {/* Dropdown menu — always available on all screen sizes */}
      {menuOpen && (
        <>
          <div className="navbar-backdrop" onClick={() => setMenuOpen(false)} />
          <nav className="navbar-menu" aria-label="Site navigation">
            <button className="navbar-menu-link" onClick={() => navigate('')}>Home</button>
            <button className="navbar-menu-link" onClick={() => navigate('about')}>About Us</button>
            <button
              className={`navbar-menu-link navbar-menu-accordion ${productsOpen ? 'open' : ''}`}
              onClick={() => setProductsOpen(v => !v)}
              aria-expanded={productsOpen}
            >
              <span>Products</span>
              <span className="navbar-menu-chevron">{productsOpen ? '⌃' : '⌄'}</span>
            </button>
            {productsOpen && (
              <div className="navbar-products-panel">
                {NAV_PRODUCTS.map(({ id, label, icon, detail, hue }) => (
                  <button key={id} className="navbar-product-item" onClick={() => navigate(`product/${id}`)}>
                    <span className={`navbar-product-icon hue-${hue}`}>{icon}</span>
                    <span className="navbar-product-text"><b>{label}</b><small>{detail}</small></span>
                    <span className="navbar-product-arrow">→</span>
                  </button>
                ))}
              </div>
            )}
            <button className="navbar-menu-link" onClick={() => navigate('pricing')}>Pricing</button>
            <div className="navbar-menu-divider" />
            <button className="navbar-menu-link" onClick={() => navigate('login')}>Log in</button>
          </nav>
        </>
      )}
    </header>
  )
}
function PublicRouter() {
  const [route, setRoute] = useState(() => window.location.hash.slice(1) || 'landing')
  const [userName, setUserName] = useState('')
  const [userEmail, setUserEmail] = useState('')
  const [theme, setTheme] = useState(() => localStorage.getItem('atelier-theme') || 'dark')

  // Apply theme class to <html> — covers ALL pages
  useEffect(() => {
    document.documentElement.dataset.theme = theme
    document.documentElement.className = `theme-${theme}`
    localStorage.setItem('atelier-theme', theme)
  }, [theme])

  useEffect(() => {
    const onHashChange = () => {
      setRoute(window.location.hash.slice(1) || 'landing')
      window.scrollTo({ top: 0, behavior: 'instant' })
    }
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  if (route === 'login') return <LoginPage onLogin={(name, email) => { setUserName(name); setUserEmail(email); window.location.hash = 'app' }} />
  if (route === 'app') return <App userName={userName} userEmail={userEmail} theme={theme} setTheme={setTheme} />
  if (route === 'about') return <AboutPage theme={theme} setTheme={setTheme} />
  if (route === 'pricing') return <PricingPage theme={theme} setTheme={setTheme} />
  if (route.startsWith('product/')) return <ProductPage product={PRODUCT_PAGES[route.split('/')[1]] || PRODUCT_PAGES.presentations} theme={theme} setTheme={setTheme} />
  return <LandingPage theme={theme} setTheme={setTheme} />
}

function PricingPage({ theme, setTheme }) {
  const plans = [
    {
      name: 'Free',
      price: '$0',
      period: 'forever',
      description: 'Perfect for getting started and exploring what Atelier can do.',
      cta: 'Get started free',
      ctaHash: 'login',
      highlight: false,
      features: [
        '5 projects per month',
        'Presentations, documents & graphics',
        'Basic AI generation',
        'PDF export',
        '500 MB storage',
        'Community support',
      ],
    },
    {
      name: 'Pro',
      price: '$16',
      period: 'per month',
      description: 'For creators and professionals who need more power and flexibility.',
      cta: 'Start Pro free for 14 days',
      ctaHash: 'login',
      highlight: true,
      badge: 'Most popular',
      features: [
        'Unlimited projects',
        'All content types incl. web pages & social',
        'Advanced AI generation',
        'PDF, PPTX & web export',
        'Custom brand styles',
        'Image generation studio',
        '50 GB storage',
        'Priority support',
      ],
    },
    {
      name: 'Team',
      price: '$39',
      period: 'per seat / month',
      description: 'Collaborate, share brand kits, and keep your whole team in sync.',
      cta: 'Talk to us',
      ctaHash: 'login',
      highlight: false,
      features: [
        'Everything in Pro',
        'Unlimited team members',
        'Shared brand kit & templates',
        'Team workspaces',
        'Advanced permissions',
        'Analytics & reporting',
        '500 GB storage',
        'Dedicated account manager',
      ],
    },
  ]

  return (
    <main className="pricing-page">
      <Navbar theme={theme} setTheme={setTheme} />
      <section className="pricing-hero">
        <span className="pricing-kicker">SIMPLE PRICING</span>
        <h1>Pick the plan that fits<br />your creative ambition.</h1>
        <p>Start free. Upgrade when you're ready. No hidden fees.</p>
      </section>

      <section className="pricing-grid">
        {plans.map(plan => (
          <article key={plan.name} className={`pricing-card ${plan.highlight ? 'pricing-card-highlight' : ''}`}>
            {plan.badge && <span className="pricing-badge">{plan.badge}</span>}
            <div className="pricing-card-top">
              <h2>{plan.name}</h2>
              <div className="pricing-price">
                <b>{plan.price}</b>
                <small>{plan.period}</small>
              </div>
              <p>{plan.description}</p>
              <button
                className={plan.highlight ? 'pricing-cta-primary' : 'pricing-cta-secondary'}
                onClick={() => { window.location.hash = plan.ctaHash }}
              >
                {plan.cta}
              </button>
            </div>
            <ul className="pricing-features">
              {plan.features.map(f => (
                <li key={f}><span className="pricing-check">✓</span>{f}</li>
              ))}
            </ul>
          </article>
        ))}
      </section>

      <section className="pricing-faq">
        <h2>Common questions</h2>
        <div className="faq-grid">
          {[
            ['Can I change plans later?', 'Yes — upgrade or downgrade any time. Changes take effect on your next billing cycle.'],
            ['Is there a free trial?', 'Pro includes a 14-day free trial with no credit card required.'],
            ['What payment methods do you accept?', 'We accept all major credit cards via Stripe. Team plans can also be invoiced.'],
            ['Do unused credits roll over?', 'Free plan limits reset monthly. Pro and Team have no hard caps on generation.'],
          ].map(([q, a]) => (
            <div key={q} className="faq-item">
              <b>{q}</b>
              <p>{a}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  )
}

function PublicBrand() { return <button className="public-brand" onClick={() => { window.location.hash = '' }}><span>✦</span>ATELIER</button> }

function LandingPage({ theme, setTheme }) {
  useCursorGlow()
  useParallax()
  return (
    <Scene3D>
    <main className="landing-page lp-enhanced">
      <ScrollProgressBar />
      <Navbar theme={theme} setTheme={setTheme} />

      {/* ── Hero ── */}
      <section className="landing-hero hero-3d">
        <ParticlesBg count={45} theme={theme} />
        <div className="hero-blob hero-blob-1" aria-hidden="true"/>
        <div className="hero-blob hero-blob-2" aria-hidden="true"/>
        <div className="hero-blob hero-blob-3" aria-hidden="true"/>

        {/* Floating 3D shapes in hero */}
        <FloatingShape shape="cube"    colour="rgba(139,92,246,.55)"  size={44} className="fs-h1" />
        <FloatingShape shape="ring"    colour="rgba(59,130,246,.5)"   size={70} className="fs-h2" />
        <FloatingShape shape="sphere"  colour="rgba(236,72,153,.45)"  size={32} className="fs-h3" />
        <FloatingShape shape="pyramid" colour="rgba(245,158,11,.5)"   size={38} className="fs-h4" />

        <div className="hero-copy lp-hero-copy-anim" data-depth="-0.04">
          <span className="launch-tag launch-tag-anim"><i></i> THE CREATIVE AI WORKSPACE</span>
          <h1 className="hero-h1-split">
            {'Turn a thought'.split('').map((ch, i) => (
              <span key={`a${i}`} className="hero-char" style={{ animationDelay: `${0.3 + i * 0.03}s` }}>{ch === ' ' ? '\u00a0' : ch}</span>
            ))}
            <br/>
            {'into something'.split('').map((ch, i) => (
              <span key={`b${i}`} className="hero-char" style={{ animationDelay: `${0.7 + i * 0.03}s` }}>{ch === ' ' ? '\u00a0' : ch}</span>
            ))}
            <br/>
            <em className="hero-em-word" style={{ animationDelay: '1.15s' }}>brilliant.</em>
          </h1>
          <p className="hero-sub-anim">Atelier makes it effortless to create presentations, webpages, documents, and visuals that feel unmistakably yours.</p>
          <div className="hero-actions hero-actions-anim">
            <MagneticBtn className="hero-cta" onClick={() => { window.location.hash = 'login' }}>
              Start creating for free <span>→</span>
            </MagneticBtn>
            <button className="watch-button"><i>▶</i> See how it works</button>
          </div>
          <div className="trusted-line trusted-line-anim">
            <div className="avatar-stack"><i></i><i></i><i></i><b>+</b></div>
            <span>Join <b>20,000+ teams</b> creating with Atelier</span>
          </div>
        </div>
        <div data-depth="0.06" className="hero-gallery-3d-wrap">
          <HeroGallery />
        </div>
      </section>

      {/* ── Marquee strip ── */}
      <div className="landing-marquee-wrap lp-marquee-animated">
        <div className="landing-marquee">
          {['Presentations','Web pages','Documents','Social posts','Graphics','Pitch decks','Reports','Infographics','Portfolios','Proposals'].map(t => (
            <span key={t}><b>✦</b> {t}</span>
          ))}
          {['Presentations','Web pages','Documents','Social posts','Graphics','Pitch decks','Reports','Infographics','Portfolios','Proposals'].map(t => (
            <span key={t+'2'}><b>✦</b> {t}</span>
          ))}
        </div>
      </div>

      {/* ── About ── */}
      <section id="landing-about" className="landing-about section-3d">
        <FloatingShape shape="ring"   colour="rgba(139,92,246,.4)"  size={90} className="fs-about-1" />
        <FloatingShape shape="cube"   colour="rgba(59,130,246,.35)" size={28} className="fs-about-2" />
        <FloatingShape shape="sphere" colour="rgba(236,72,153,.3)"  size={20} className="fs-about-3" />
        <AnimatedSection className="lp-about-anim-text">
        <div className="landing-about-text">
          <span className="lp-kicker">ABOUT ATELIER</span>
          <h2>We believe great ideas deserve <em>beautiful</em> expression.</h2>
          <p>Atelier is an AI-powered creative workspace that shortens the distance between your thinking and your best work. Whether you're a solo founder, a designer, or a global team — Atelier gives you the tools to create content that's clear, compelling, and unmistakably yours.</p>
          <p>Founded in 2024, we've helped over 120,000 creative teams produce work they're proud to share.</p>
          <button className="lp-text-cta" onClick={() => { window.location.hash = 'about' }}>Our full story <span>→</span></button>
        </div>
        </AnimatedSection>
        <AnimatedSection className="lp-about-anim-stats" delay={100}>
        <div className="landing-about-stats lp-stats-glassy">
          {[['2.1B+','Ideas shaped'],['120K+','Teams onboard'],['7.4M','Canvases shared'],['4.9★','Average rating']].map(([v,l]) => (
            <div key={l} className="lp-stat"><b>{v}</b><small>{l}</small></div>
          ))}
        </div>
        </AnimatedSection>
      </section>

      {/* ── Products ── */}
      <section className="landing-products section-3d">
        <FloatingShape shape="pyramid" colour="rgba(245,158,11,.45)" size={50} className="fs-prod-1" />
        <FloatingShape shape="ring"    colour="rgba(99,102,241,.4)"  size={60} className="fs-prod-2" />
        <AnimatedSection>
        <div className="lp-section-head">
          <span className="lp-kicker">WHAT YOU CAN CREATE</span>
          <h2>One platform. Every format.</h2>
          <p>Pick the format that fits your idea — then let Atelier handle the rest.</p>
        </div>
        </AnimatedSection>
        <div className="lp-products-grid">
          {[
            {
              id:'presentations', hue:'violet', label:'Presentations',
              desc:'Go from a rough thought to a polished, on-brand deck in minutes.',
              cta:'Create a presentation',
              visual: (
                <div className="lppc-visual lppc-visual-violet">
                  <span className="lppc-product-name">Presentations</span>
                  <div className="lppc-slide lppc-slide-1">
                    <span>ATELIER</span>
                    <h4>The future<br/>of work.</h4>
                    <div className="lppc-lines"><i/><i/><i/></div>
                  </div>
                  <div className="lppc-slide lppc-slide-2"><i/><i/><i/><i/></div>
                  <div className="lppc-slide lppc-slide-3"><i/><i/></div>
                  <div className="lppc-badge">01 / 12</div>
                  <div className="lppc-glow lppc-glow-violet"/>
                </div>
              ),
            },
            {
              id:'websites', hue:'sky', label:'Web pages',
              desc:'Describe your idea and Atelier turns it into a responsive landing page — no code required.',
              cta:'Build a web page',
              visual: (
                <div className="lppc-visual lppc-visual-sky">
                  <span className="lppc-product-name">Web pages</span>
                  <div className="lppc-browser">
                    <div className="lppc-browser-bar"><i/><i/><i/><span>atelier.ai/page</span></div>
                    <div className="lppc-browser-body">
                      <div className="lppc-web-hero"><b>Make something<br/>beautiful.</b></div>
                      <div className="lppc-web-blocks"><i/><i/><i/></div>
                    </div>
                  </div>
                  <div className="lppc-glow lppc-glow-sky"/>
                </div>
              ),
            },
            {
              id:'documents', hue:'sand', label:'Documents',
              desc:'Turn your thinking into beautifully structured reports, guides, and proposals.',
              cta:'Write a document',
              visual: (
                <div className="lppc-visual lppc-visual-sand">
                  <span className="lppc-product-name">Documents</span>
                  <div className="lppc-doc lppc-doc-back"><div className="lppc-doc-header"><i/><i/></div><div className="lppc-doc-body"><i/><i/><i/></div></div>
                  <div className="lppc-doc">
                    <div className="lppc-doc-header"><i/><i/></div>
                    <div className="lppc-doc-body"><i/><i/><i/><i/><i/><i/><i/></div>
                  </div>
                  <div className="lppc-glow lppc-glow-sand"/>
                </div>
              ),
            },
            {
              id:'social', hue:'coral', label:'Social posts',
              desc:'Create scroll-stopping carousels and stories that keep your brand unmistakably consistent.',
              cta:'Design social content',
              visual: (
                <div className="lppc-visual lppc-visual-coral">
                  <span className="lppc-product-name">Social posts</span>
                  <div className="lppc-social-card lppc-sc-2"><i/><i/><i/></div>
                  <div className="lppc-social-card lppc-sc-3"><i/><i/></div>
                  <div className="lppc-social-card lppc-sc-1">
                    <span>GOOD IDEAS<br/>DESERVE<br/>DAYLIGHT.</span>
                    <b>✦</b>
                  </div>
                  <div className="lppc-glow lppc-glow-coral"/>
                </div>
              ),
            },
            {
              id:'graphics', hue:'mint', label:'Graphics',
              desc:'Explainers, infographics, and posters that make complex ideas instantly clear.',
              cta:'Make a graphic',
              visual: (
                <div className="lppc-visual lppc-visual-mint">
                  <span className="lppc-product-name">Graphics</span>
                  <div className="lppc-graphic-canvas">
                    <div className="lppc-graphic-circle lppc-gc-1"/>
                    <div className="lppc-graphic-circle lppc-gc-2"/>
                    <div className="lppc-graphic-circle lppc-gc-3"/>
                    <span className="lppc-graphic-label">INFOGRAPHIC</span>
                    <div className="lppc-graphic-bars">
                      <i style={{height:'60%'}}/><i style={{height:'85%'}}/><i style={{height:'45%'}}/><i style={{height:'75%'}}/><i style={{height:'55%'}}/>
                    </div>
                  </div>
                  <div className="lppc-glow lppc-glow-mint"/>
                </div>
              ),
            },
          ].map(({ id, hue, label, desc, cta, visual }, i) => (
            <AnimatedSection key={id} delay={i * 90}>
              <TiltCard key={id}>
              <article
                className={`lp-product-card lp-product-card-v2 lp-product-${hue} lp-card-glow`}
                onClick={() => { window.location.hash = `product/${id}` }}
                role="button"
                tabIndex={0}
                onKeyDown={e => e.key === 'Enter' && (window.location.hash = `product/${id}`)}
              >
                {visual}
                <div className="lppc-body">
                  <div className={`lppc-tag hue-${hue}`}>{label}</div>
                  <p>{desc}</p>
                  <span className="lppc-cta">{cta} <em>→</em></span>
                </div>
              </article>
              </TiltCard>
            </AnimatedSection>
          ))}
        </div>
      </section>

      {/* ── How we help ── */}
      <section className="landing-how section-3d">
        <FloatingShape shape="cube"   colour="rgba(139,92,246,.35)" size={36} className="fs-how-1" />
        <FloatingShape shape="sphere" colour="rgba(245,158,11,.35)" size={22} className="fs-how-2" />
        <AnimatedSection>
        <div className="lp-section-head">
          <span className="lp-kicker">HOW WE HELP</span>
          <h2>Everything you need to create<br />content that actually works.</h2>
        </div>
        </AnimatedSection>
        <div className="lp-how-grid">
          {[
            { icon:'⚡', title:'10× faster creation',     body:'Go from blank page to polished output in minutes, not days. Our AI handles structure, copy, and design so you can focus on the idea.',          accent:'#f59e0b', num:'01' },
            { icon:'🎨', title:'Always on-brand',          body:'Set your brand colours, fonts, and tone once. Every piece of content Atelier generates will feel unmistakably yours.',                          accent:'#8b5cf6', num:'02' },
            { icon:'✏️', title:'Fully editable',           body:'AI gives you a head start — you stay in control. Edit every word, swap every image, and reshape any layout until it\'s exactly right.',          accent:'#3b82f6', num:'03' },
            { icon:'🔗', title:'Share in one click',       body:'Export to PDF, PPTX, or a live link. Collaborate with your team in real time and share finished work with anyone, anywhere.',                    accent:'#10b981', num:'04' },
            { icon:'🖼️', title:'Built-in image studio',   body:'Generate custom illustrations, photos, and graphics without leaving Atelier. Every visual is made to fit your content perfectly.',                accent:'#ec4899', num:'05' },
            { icon:'🔒', title:'Private & secure',         body:'Your work is encrypted at rest and in transit. We never train our models on your content and you own everything you create.',                     accent:'#6366f1', num:'06' },
          ].map(({ icon, title, body, accent, num }, i) => (
            <AnimatedSection key={title} delay={i * 80}>
              <TiltCard>
              <div className="lp-how-card lp-how-card-anim" style={{'--card-accent': accent}}>
                <div className="lp-how-card-header">
                  <span className="lp-how-icon-wrap">
                    <span className="lp-how-icon">{icon}</span>
                  </span>
                  <span className="lp-how-num">{num}</span>
                </div>
                <h4>{title}</h4>
                <p>{body}</p>
                <div className="lp-how-card-shine" aria-hidden="true"/>
              </div>
              </TiltCard>
            </AnimatedSection>
          ))}
        </div>
      </section>

      {/* ── Social proof ── */}
      <section className="landing-reviews section-3d">
        <FloatingShape shape="pyramid" colour="rgba(139,92,246,.4)"  size={40} className="fs-rev-1" />
        <FloatingShape shape="ring"    colour="rgba(236,72,153,.35)" size={55} className="fs-rev-2" />
        <AnimatedSection>
        <div className="lp-section-head">
          <span className="lp-kicker">LOVED BY CREATORS</span>
          <h2>What people are saying.</h2>
        </div>
        </AnimatedSection>
        <div className="lp-reviews-grid">
          {[
            { name:'Tessa W.', role:'Founder, Orbit Studio', avatar:'TW', colour:'violet', stars:5, text:'"The fastest way we\'ve found to turn strategy into something people can actually see. We cut our deck creation time by 80%."' },
            { name:'Marcos R.', role:'Product Lead, Beacon', avatar:'MR', colour:'sky', stars:5, text:'"Atelier\'s AI gets our brand voice right every single time. It feels less like a tool and more like a creative partner."' },
            { name:'Priya N.', role:'Content Strategist', avatar:'PN', colour:'mint', stars:5, text:'"I used to spend half my week writing reports. Now I do it in an afternoon and the output is genuinely better than before."' },
            { name:'James K.', role:'Marketing Director', avatar:'JK', colour:'coral', stars:5, text:'"Our whole team switched to Atelier in a week. The collaboration features and brand kit mean everyone\'s always aligned."' },
            { name:'Lena F.', role:'UX Designer, Ramp', avatar:'LF', colour:'sand', stars:5, text:'"The image studio alone is worth it. I generate custom illustrations for every presentation and they always look incredible."' },
            { name:'David S.', role:'CEO, Northfield', avatar:'DS', colour:'peach', stars:5, text:'"We pitched our Series B using a deck built entirely in Atelier. The investors asked who designed it. The answer surprised them."' },
          ].map(({ name, role, avatar, colour, stars, text }, i) => (
            <AnimatedSection key={name} delay={i * 70}>
            <article className="lp-review-card lp-review-card-anim">
              <div className="lp-review-stars">{'★'.repeat(stars)}</div>
              <p>{text}</p>
              <div className="lp-review-author">
                <div className={`lp-review-avatar colour-${colour}`}>{avatar}</div>
                <div><b>{name}</b><small>{role}</small></div>
              </div>
            </article>
            </AnimatedSection>
          ))}
        </div>
      </section>

      {/* ── CTA banner ── */}
      <section className="landing-cta-banner lp-cta-animated">
        <div className="lp-cta-orb lp-orb-1" aria-hidden="true"/>
        <div className="lp-cta-orb lp-orb-2" aria-hidden="true"/>
        <div className="lp-cta-orb lp-orb-3" aria-hidden="true"/>
        <span className="lp-kicker light">GET STARTED TODAY</span>
        <h2>Your next great idea<br />is ready when you are.</h2>
        <p>Join 20,000+ teams already creating with Atelier. Free to start, no credit card required.</p>
        <div className="landing-cta-actions">
          <MagneticBtn className="hero-cta" onClick={() => { window.location.hash = 'login' }}>Start for free <span>→</span></MagneticBtn>
          <MagneticBtn className="lp-ghost-cta" onClick={() => { window.location.hash = 'pricing' }}>See pricing</MagneticBtn>
        </div>
      </section>

      {/* ── Contact ── */}
      <LandingContact />

      {/* ── Footer ── */}
      <LandingFooter />
    </main>
    </Scene3D>
  )
}

function LandingContact() {
  const [form, setForm] = useState({ name: '', email: '', message: '' })
  const [sent, setSent] = useState(false)
  function handleSubmit(e) {
    e.preventDefault()
    setSent(true)
  }
  return (
    <section id="contact" className="landing-contact">
      <div className="lp-section-head">
        <span className="lp-kicker">GET IN TOUCH</span>
        <h2>We'd love to hear from you.</h2>
        <p>Questions, feedback, or partnership inquiries — drop us a message and we'll get back to you within one business day.</p>
      </div>
      <div className="lp-contact-wrap">
        <div className="lp-contact-info">
          <div className="lp-contact-item"><span>✉</span><div><b>Email us</b><small>hello@atelier.ai</small></div></div>
          <div className="lp-contact-item"><span>💬</span><div><b>Live chat</b><small>Available Mon–Fri, 9am–6pm EST</small></div></div>
          <div className="lp-contact-item"><span>🏢</span><div><b>Office</b><small>340 Pine St, San Francisco, CA 94104</small></div></div>
          <div className="lp-contact-item"><span>📞</span><div><b>Phone</b><small>+1 (415) 000-0000</small></div></div>
        </div>
        {sent ? (
          <div className="lp-contact-success">
            <span>✓</span>
            <h3>Message sent!</h3>
            <p>Thanks for reaching out. We'll be in touch shortly.</p>
          </div>
        ) : (
          <form className="lp-contact-form" onSubmit={handleSubmit}>
            <label>
              Your name
              <input type="text" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} placeholder="Jane Smith" required />
            </label>
            <label>
              Email address
              <input type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} placeholder="you@company.com" required />
            </label>
            <label>
              Message
              <textarea rows={5} value={form.message} onChange={e => setForm({ ...form, message: e.target.value })} placeholder="Tell us what's on your mind…" required />
            </label>
            <button type="submit" className="hero-cta">Send message <span>→</span></button>
          </form>
        )}
      </div>
    </section>
  )
}

function LandingFooter() {
  return (
    <footer className="landing-footer">
      <div className="lf-top">
        <div className="lf-brand">
          <button className="nav-logo" onClick={() => { window.location.hash = '' }}>
            <span className="nav-logo-icon">
              <svg viewBox="0 0 36 36" fill="none">
                <circle cx="18" cy="18" r="17" stroke="currentColor" strokeWidth="2"/>
                <circle cx="18" cy="18" r="8" stroke="currentColor" strokeWidth="2"/>
                <circle cx="18" cy="18" r="2.5" fill="currentColor"/>
                <line x1="18" y1="1" x2="18" y2="10" stroke="currentColor" strokeWidth="2"/>
                <line x1="18" y1="26" x2="18" y2="35" stroke="currentColor" strokeWidth="2"/>
                <line x1="1" y1="18" x2="10" y2="18" stroke="currentColor" strokeWidth="2"/>
                <line x1="26" y1="18" x2="35" y2="18" stroke="currentColor" strokeWidth="2"/>
              </svg>
            </span>
            <span className="nav-logo-name" style={{color:'#fff'}}>Atelier</span>
          </button>
          <p>The AI-powered creative workspace for teams who care about the quality of their work.</p>
          <div className="lf-socials">
            {[['Twitter / X','𝕏'],['LinkedIn','in'],['Instagram','◎'],['YouTube','▶'],['GitHub','⌥']].map(([name, icon]) => (
              <button key={name} className="lf-social-btn" aria-label={name} title={name}>{icon}</button>
            ))}
          </div>
        </div>
        <div className="lf-links">
          <div className="lf-col">
            <b>Product</b>
            {['Presentations','Web pages','Documents','Social posts','Graphics'].map(l => (
              <button key={l} onClick={() => { window.location.hash = `product/${l.toLowerCase().replace(/ /g,'')}` }}>{l}</button>
            ))}
          </div>
          <div className="lf-col">
            <b>Company</b>
            {[['About Us','about'],['Pricing','pricing'],['Blog',''],['Careers',''],['Press','']].map(([l,h]) => (
              <button key={l} onClick={() => { if(h) window.location.hash = h }}>{l}</button>
            ))}
          </div>
          <div className="lf-col">
            <b>Resources</b>
            {['Help centre','Tutorials','Templates','API docs','Status'].map(l => (
              <button key={l}>{l}</button>
            ))}
          </div>
          <div className="lf-col">
            <b>Legal</b>
            {['Privacy policy','Terms of use','Cookie settings','Security','Accessibility'].map(l => (
              <button key={l}>{l}</button>
            ))}
          </div>
        </div>
      </div>
      <div className="lf-bottom">
        <p>© {new Date().getFullYear()} Atelier, Inc. All rights reserved.</p>
        <p>Made with ✦ in San Francisco</p>
      </div>
    </footer>
  )
}

function AboutPage({ theme, setTheme }) {
  const [openPrinciple, setOpenPrinciple] = useState(0)
  const principles = [
    ['Make the useful beautiful', 'Craft is not decoration. It is how an idea earns attention, builds trust, and gets remembered.', 'blue'],
    ['Stay curious', 'We keep asking better questions, testing the edges, and leaving room to be surprised by the answer.', 'green'],
    ['Move with care', 'Speed matters, but thoughtfulness matters more. We move quickly without losing the people we build for.', 'pink'],
    ['Raise the room', 'Great creative work invites more people in. We share context, credit, and the stage.', 'orange'],
  ]
  return <main className="about-page"><Navbar theme={theme} setTheme={setTheme} /><section className="about-hero"><div className="about-stars" aria-hidden="true">✦ · ✧ · ✦ ·</div><div className="about-cloud cloud-one"></div><div className="about-cloud cloud-two"></div><div className="about-hero-copy"><span>ABOUT ATELIER</span><h1>We build tools for<br /><em>imagination.</em></h1><p>Technology should make creative work feel more human—not less.</p></div><button className="about-scroll" onClick={() => document.getElementById('about-story')?.scrollIntoView({ behavior: 'smooth' })}>Discover our story <i>↓</i></button></section><section id="about-story" className="about-story"><h2>A more <em>generous</em> way<br />to make and share.</h2><div className="story-gallery"><div className="story-card story-card-left"><div className="story-cat"><i></i><b>✦</b></div></div><article><span>OUR POINT OF VIEW</span><p>Atelier began with a simple belief: the distance between a good idea and a beautiful expression should be shorter.</p><p>We are building a creative workspace that helps anyone turn their thinking into work they are proud to put in the world.</p><b>Less blank-page energy. More possibility.</b></article><div className="story-card story-card-right"><div className="story-night"><i></i><i></i><i></i><b>✦</b></div></div></div></section><section className="about-impact"><div className="about-section-heading"><span>FROM A SMALL SPARK</span><h2>To something shared.</h2><p>We are still at the beginning, and the momentum is unmistakable.</p></div><div className="impact-grid"><ImpactStat symbol="✦" value="2.1B" label="Ideas shaped in Atelier" colour="blue" /><ImpactStat symbol="↗" value="120K" label="Creative teams building" colour="green" /><ImpactStat symbol="◌" value="7.4M" label="Canvases shared" colour="orange" /><ImpactStat symbol="✺" value="24" label="Time zones connected" colour="pink" /></div></section><section className="about-team"><div className="team-copy"><span>THE PEOPLE BEHIND THE CANVAS</span><h2>Powered by a small team with <em>wide-open</em> minds.</h2><p>We are designers, engineers, writers, and good listeners building from wherever curious people gather.</p><div className="team-tags">{['Night owls', 'Dog people', 'Weekend hikers', 'Detail obsessives', 'Gardeners', 'Playlisters', 'Big thinkers', 'And you?'].map((tag, i) => <i key={tag} className={`tag-${i % 4}`}>{tag}</i>)}</div><button onClick={() => { window.location.hash = 'login' }}>Meet the makers <b>→</b></button></div><TeamMosaic /></section><section className="about-principles"><span>HOW WE SHOW UP</span><h2>Principles we operate by.</h2><div className="principles-list">{principles.map(([title, text, colour], index) => <article className={`principle ${colour} ${openPrinciple === index ? 'open' : ''}`} key={title}><button onClick={() => setOpenPrinciple(openPrinciple === index ? -1 : index)} aria-expanded={openPrinciple === index}><b>{title}</b><i>{openPrinciple === index ? '−' : '+'}</i></button>{openPrinciple === index && <p>{text}</p>}</article>)}</div></section><section className="about-careers"><div className="career-stars" aria-hidden="true"></div><div><span>WE ARE GROWING</span><h2>Ready to imagine how great ideas get into the universe?</h2><button onClick={() => { window.location.hash = 'login' }}>Explore Atelier <b>→</b></button></div><div className="career-cards"><i></i><i></i><i><span>THE NEXT<br />GREAT<br />THING</span></i></div></section></main>
}

function ImpactStat({ symbol, value, label, colour }) { return <article className={`impact-stat ${colour}`}><span>{symbol}</span><small>{label}</small><b>{value}</b></article> }

function TeamMosaic() { return <div className="team-mosaic"><div className="mosaic-photo photo-one"><i></i><span>CREATING</span></div><div className="mosaic-photo photo-two"><i></i><span>TOGETHER</span></div><div className="mosaic-photo photo-three"><i></i><span>IN COLOR</span></div><div className="mosaic-photo photo-four"><i></i><span>WITH CARE</span></div><div className="mosaic-note">Small team.<br /><em>Big sky.</em></div></div> }

function ProductPage({ product, theme, setTheme }) {
  const [slide, setSlide] = useState(0)
  const steps = ['Describe your idea', 'Choose a direction', 'Refine every detail', 'Share it with the world']
  return <main className={`product-page product-${product.hue}`}><Navbar theme={theme} setTheme={setTheme} /><section className="product-hero"><div className="product-copy"><span className="launch-tag"><i></i> {product.kicker}</span><h1>{product.title}</h1><p>{product.description}</p><button className="hero-cta" onClick={() => { window.location.hash = 'login' }}>{product.action} <span>→</span></button><p className="product-stat"><b>✦</b> {product.stat}</p></div><ProductMockup product={product} /></section><section className="product-examples"><div className="section-kicker"><span>MAKE IT YOURS</span><h2>Build anything, beautifully.</h2><p>A starting point for every kind of work.</p></div><div className="examples-rail">{product.examples.map((name, index) => <article className={`example-card example-${index}`} key={name}><div className="example-window"><i></i><i></i><i></i></div><div className="example-art"><span>{product.kicker}</span><h3>{name}</h3><b>{index === 0 ? '✦' : String(index + 1).padStart(2, '0')}</b><div className="example-lines"><i></i><i></i><i></i></div></div><p>{name}</p></article>)}</div></section><section className="product-steps"><div><span className="launch-tag"><i></i> A SIMPLE, FLEXIBLE PROCESS</span><h2>From an idea to<br />something <em>real.</em></h2></div><div className="steps-list">{steps.map((step, index) => <button className={slide === index ? 'step-active' : ''} key={step} onClick={() => setSlide(index)}><span>{String(index + 1).padStart(2, '0')}</span><div><b>{step}</b><p>{index === 0 ? 'Start with a thought, a prompt, or your existing content.' : index === 1 ? 'Pick a visual direction that feels like you.' : index === 2 ? 'Edit, rearrange, and make the work fully yours.' : 'Invite collaborators and share your finished work.'}</p></div></button>)}</div></section><section className="product-cta"><p>{product.kicker}</p><h2>Your next great idea<br />is ready when you are.</h2><button onClick={() => { window.location.hash = 'login' }}>Start for free <span>→</span></button></section></main>
}

function ProductMockup({ product }) { return <div className="product-mockup"><div className="mockup-browser"><div className="mockup-bar"><i></i><i></i><i></i><span>atelier / create</span><b>↗</b></div><div className="mockup-canvas"><div className="mockup-side"><i></i><i></i><i></i><i></i></div><div className="mockup-content"><span>{product.label.toUpperCase()}</span><h2>{product.label === 'Websites' ? 'Make a home for your ideas.' : product.label === 'Social Media' ? 'Make it move.' : product.label === 'Graphics' ? 'Complex, made clear.' : product.label === 'Documents' ? 'The art of clarity.' : 'A new point of view.'}</h2><div className="mockup-pills"><i></i><i></i><i></i></div><div className="mockup-shape"></div></div><div className="mockup-tool">✦ <b>Make it better</b></div></div></div><div className="mockup-floating left"><span>◌</span><div><b>Fully editable</b><small>Make every detail yours.</small></div></div><div className="mockup-floating right"><span>✦</span><div><b>Made in moments</b><small>Start with an idea.</small></div></div></div> }

function HeroGallery() { return <div className="hero-gallery"><div className="gallery-orbit orbit-one"></div><div className="gallery-orbit orbit-two"></div><article className="gallery-card website-card"><div className="mini-browser"><i></i><i></i><i></i><span></span></div><div className="website-art"><small>SUMMER / 2026</small><h3>Find your<br /><em>rhythm.</em></h3><b>✺</b></div></article><article className="gallery-card pitch-card"><div className="pitch-badge">ATELIER × ORBIT</div><h3>The next<br />chapter of work.</h3><div className="pitch-sphere"></div><div className="pitch-footer"><span>STRATEGY / 2026</span><b>01 — 12</b></div></article><article className="gallery-card social-card"><div className="social-sun"></div><p>GOOD IDEAS<br />DESERVE<br /><em>DAYLIGHT.</em></p><span>✦</span></article><div className="floating-note"><span>✦</span><div><b>Make it yours</b><small>Every detail is editable.</small></div></div><div className="cursor-chip"><i>✦</i> Better writing</div></div> }

function LoginPage({ onLogin }) {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [showPassword, setShowPassword] = useState(false)

  function deriveDisplayName() {
    if (mode === 'signup' && name.trim()) return name.trim()
    if (email.trim()) return email.trim().split('@')[0]
    return ''
  }

  function enterStudio(event) { event.preventDefault(); onLogin(deriveDisplayName(), email.trim()) }
  function continueWithGoogle() { onLogin(name.trim() || 'there', name.trim() ? `${name.trim().toLowerCase().replace(/\s+/g,'.')}@gmail.com` : 'user@gmail.com') }
  return <main className="auth-page"><section className="auth-aside"><PublicBrand /><div className="auth-aside-copy"><span className="launch-tag"><i></i> CREATE WITHOUT LIMITS</span><h1>Your ideas deserve<br />a beautiful <em>home.</em></h1><p>From first thought to final polish, Atelier helps you move with confidence.</p></div><div className="auth-art"><div className="auth-paper"><span>ATELIER / 2026</span><h2>The shape<br />of a good idea.</h2><i></i><b>✦</b></div><div className="auth-roundel">Make<br />something<br /><em>matter.</em></div></div><p className="auth-quote">“The fastest way we’ve found to turn strategy into something people can actually see.” <b>— TESSA W., FOUNDER</b></p></section><section className="auth-panel"><div className="auth-mobile-brand"><PublicBrand /></div><div className="auth-form-wrap"><button className="auth-back" onClick={() => { window.location.hash = '' }}>← Back</button><h1>{mode === 'login' ? 'Welcome back.' : 'Create your account.'}</h1><p className="auth-subcopy">{mode === 'login' ? 'Sign in to return to your creative workspace.' : 'Start creating polished work in minutes — for free.'}</p><button className="sso-button" onClick={continueWithGoogle}><span className="google-mark">G</span> Continue with Google</button><div className="or-divider"><span>or continue with email</span></div><form onSubmit={enterStudio}>{mode === 'signup' && <label>Full name<input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="Your name" /></label>}<label>Email address<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@company.com" required /></label><label>Password<div className="password-wrap"><input type={showPassword ? 'text' : 'password'} placeholder="Enter your password" required /><button type="button" onClick={() => setShowPassword(!showPassword)}>{showPassword ? 'Hide' : 'Show'}</button></div></label>{mode === 'login' && <button type="button" className="forgot-link">Forgot password?</button>}<button className="auth-submit" type="submit">{mode === 'login' ? 'Sign in to Atelier' : 'Create my free account'} <span>→</span></button></form><p className="auth-switch">{mode === 'login' ? 'New to Atelier?' : 'Already have an account?'} <button onClick={() => setMode(mode === 'login' ? 'signup' : 'login')}>{mode === 'login' ? 'Start for free' : 'Sign in'}</button></p><p className="auth-terms">By continuing, you agree to Atelier’s <button>Terms of use</button> and <button>Privacy policy</button>.</p></div></section></main>
}

function SidebarUserMenu({ userName, userEmail, theme, setTheme }) {
  const [open, setOpen] = useState(false)
  const [accounts, setAccounts] = useState(() => userEmail ? [userEmail] : [])
  const [activeIndex, setActiveIndex] = useState(0)
  const [addingAccount, setAddingAccount] = useState(false)
  const [newEmail, setNewEmail] = useState('')
  const menuRef = useRef(null)

  useEffect(() => {
    if (userEmail && !accounts.includes(userEmail)) {
      setAccounts(prev => [userEmail, ...prev])
      setActiveIndex(0)
    }
  }, [userEmail])

  useEffect(() => {
    if (!open) return
    function handle(e) { if (menuRef.current && !menuRef.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', handle)
    return () => document.removeEventListener('mousedown', handle)
  }, [open])

  function getInitials(email) {
    if (!email) return '?'
    const local = email.split('@')[0]
    const parts = local.split(/[._-]/)
    if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
    return local.slice(0, 2).toUpperCase()
  }

  const AVATAR_COLOURS = [
    '#1a3fa8','#7c3aed','#0369a1','#be123c','#166534','#92400e','#1d4ed8','#6d28d9',
  ]
  function getAvatarColour(email) {
    if (!email) return AVATAR_COLOURS[0]
    let hash = 0
    for (let i = 0; i < email.length; i++) hash = email.charCodeAt(i) + ((hash << 5) - hash)
    return AVATAR_COLOURS[Math.abs(hash) % AVATAR_COLOURS.length]
  }

  function switchAccount(index) {
    setActiveIndex(index)
    setOpen(false)
  }

  const activeEmail = accounts[activeIndex] || userEmail || ''
  const displayName = activeEmail.split('@')[0] || userName || 'My account'
  const displayEmail = activeEmail || 'user@atelier.ai'

  function addAccount(e) {
    e.preventDefault()
    const trimmed = newEmail.trim()
    if (trimmed && !accounts.includes(trimmed)) {
      setAccounts(prev => [...prev, trimmed])
      // switch to the new account immediately
      setActiveIndex(accounts.length)
    }
    setNewEmail('')
    setAddingAccount(false)
  }

  function signOut() {
    setOpen(false)
    window.location.hash = ''
  }

  return (
    <div className="sidebar-user-wrap" ref={menuRef}>
      {open && (
        <div className="sidebar-user-menu">
          {/* Theme toggle */}
          <div className="sum-theme-row">
            <span className="sum-label">Appearance</span>
            <div className="sum-theme-toggle">
              <button className={`sum-theme-btn ${theme === 'light' ? 'active' : ''}`} onClick={() => setTheme('light')}>☀ Light</button>
              <button className={`sum-theme-btn ${theme === 'dark' ? 'active' : ''}`} onClick={() => setTheme('dark')}>☾ Dark</button>
            </div>
          </div>

          <div className="sum-divider" />

          <span className="sum-section-label">Accounts</span>
          {accounts.map((email, i) => (
            <button
              key={email}
              className={`sum-account-row ${i === activeIndex ? 'sum-account-active' : ''}`}
              onClick={() => switchAccount(i)}
              title={`Switch to ${email}`}
            >
              <div className="sum-account-avatar" style={{ background: getAvatarColour(email) }}>{getInitials(email)}</div>
              <span className="sum-account-email">{email}</span>
              {i === activeIndex
                ? <span className="sum-account-check">✓</span>
                : <span className="sum-account-switch">Switch</span>
              }
            </button>
          ))}

          {addingAccount ? (
            <form className="sum-add-form" onSubmit={addAccount}>
              <input type="email" value={newEmail} onChange={e => setNewEmail(e.target.value)} placeholder="new@gmail.com" autoFocus />
              <div className="sum-add-actions">
                <button type="submit">Add</button>
                <button type="button" onClick={() => setAddingAccount(false)}>Cancel</button>
              </div>
            </form>
          ) : (
            <button className="sum-add-btn" onClick={() => setAddingAccount(true)}>
              <span>+</span> Add another account
            </button>
          )}

          <div className="sum-divider" />
          <button className="sum-signout-btn" onClick={signOut}><span>↪</span> Sign out</button>
        </div>
      )}

      <button className="sidebar-user-btn" onClick={() => setOpen(v => !v)} title={displayEmail}>
        <div className="avatar" style={{ background: getAvatarColour(activeEmail) }}>{getInitials(activeEmail)}</div>
        <div className="sidebar-user-info">
          <span className="sidebar-user-name">{displayName}</span>
          <span className="sidebar-user-email">{displayEmail}</span>
        </div>
        <span className="sidebar-user-chevron">⌄</span>
      </button>
    </div>
  )
}

function App({ userName = '', userEmail = '', theme = 'dark', setTheme = () => {} }) {
  const [view, setView] = useState('home')
  const [contentType, setContentType] = useState('presentation')
  const [prompt, setPrompt] = useState('')
  const [config, setConfig] = useState({ slideCount: 10, style: 'Modern', language: 'English' })
  const [project, setProject] = useState(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState(null)
  const [activeBlock, setActiveBlock] = useState(null)
  const [imagePrompt, setImagePrompt] = useState('')
  const [exporting, setExporting] = useState(false)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false)
  const [isMobile, setIsMobile] = useState(() => window.innerWidth <= 900)

  useEffect(() => {
    const onResize = () => setIsMobile(window.innerWidth <= 900)
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  const typeMeta = TYPE_CONFIG[contentType]
  const slides = useMemo(() => project?.outline?.slides || project?.outline?.sections || [], [project])
  const blocks = project?.blocks || []

  useEffect(() => {
    const next = { [typeMeta.countKey]: typeMeta.count, [typeMeta.secondaryKey]: typeMeta.options[0], language: 'English' }
    setConfig(next)
  }, [contentType])

  function showNotice(message, type = 'info') {
    setNotice({ message, type })
    window.setTimeout(() => setNotice(null), 4500)
  }

  async function createOutline() {
    if (!prompt.trim()) return showNotice('Tell Atelier what you want to make first.', 'error')
    setBusy(true)
    try {
      const result = await api.createOutline({ prompt, contentType, config })
      setProject(result)
      setView('outline')
      showNotice('Your outline is ready to shape.', 'success')
    } catch (error) {
      showNotice(error.message, 'error')
    } finally { setBusy(false) }
  }

  async function saveOutline(nextSlides = slides) {
    if (!project?.id) return
    setBusy(true)
    try {
      const result = await api.updateOutline(project.id, { title: project.outline?.title || prompt, slides: nextSlides, customization: project.outline?.customization || {} })
      setProject(result)
      showNotice('Outline saved.', 'success')
    } catch (error) { showNotice(error.message, 'error') } finally { setBusy(false) }
  }

  async function makeContent() {
    if (!project?.id) return
    setBusy(true)
    try {
      await api.generateContent(project.id)
      showNotice('Creating your polished content. This can take a moment.', 'info')
      const deadline = Date.now() + 90000
      let updated
      while (Date.now() < deadline) {
        await new Promise(resolve => setTimeout(resolve, 2500))
        const status = await api.projectStatus(project.id)
        if (status.status === 'completed') { updated = await api.projectContent(project.id); break }
        if (status.status === 'failed') throw new Error('Content generation did not complete. Please try again.')
      }
      if (!updated) throw new Error('Generation is still running. Check back in a moment.')
      setProject(updated)
      setView('editor')
      showNotice('Your canvas is ready.', 'success')
    } catch (error) { showNotice(error.message, 'error') } finally { setBusy(false) }
  }

  async function updateBlock(block, content) {
    const localBlocks = blocks.map(item => item.id === block.id ? { ...item, content: { ...item.content, ...content } } : item)
    setProject({ ...project, blocks: localBlocks })
    try { await api.updateBlock(project.id, block.id, { content }) } catch (error) { showNotice(`Couldn't save that edit: ${error.message}`, 'error') }
  }

  async function makeImage() {
    if (!imagePrompt.trim()) return
    setBusy(true)
    try {
      const result = await api.generateImage({ prompt: imagePrompt, style: 'illustration', model: 'auto-select', aspectRatio: '16:9', quality: 'fast' })
      showNotice('Image generated — copy its URL into a visual block.', 'success')
      navigator.clipboard?.writeText(result.url)
    } catch (error) { showNotice(error.message, 'error') } finally { setBusy(false) }
  }

  async function exportProject(format) {
    if (!project?.id) return
    setExporting(true)
    try {
      const result = await api.exportProject(project.id, format)
      window.open(api.exportUrl(result.downloadUrl), '_blank', 'noopener,noreferrer')
      showNotice(`${format.toUpperCase()} export is ready.`, 'success')
    } catch (error) { showNotice(error.message, 'error') } finally { setExporting(false) }
  }

  const nav = [
    ['home', '⌂', 'Home'], ['new', '+', 'Create'], ['library', '▧', 'Library'], ['images', '◈', 'Image studio'],
  ]

  return <div className={`app-shell ${sidebarCollapsed ? 'sidebar-collapsed' : ''} theme-${theme}`}>
    {/* ── Mobile top navbar — tablet/phone only ── */}
    <header className="app-mobile-topbar">
      <button
        className="app-mobile-menu-btn"
        onClick={() => setMobileSidebarOpen(true)}
        aria-label="Open navigation"
      >
        <span className="app-mobile-hamburger"><i/><i/><i/></span>
      </button>
      <button className="app-mobile-brand" onClick={() => setView('home')}>
        <span className="app-mobile-brand-mark">A</span>
        <span className="app-mobile-brand-name">Atelier</span>
      </button>
    </header>

    {/* ── Backdrop for mobile drawer ── */}
    {isMobile && mobileSidebarOpen && (
      <div
        className="app-sidebar-backdrop visible"
        onClick={() => setMobileSidebarOpen(false)}
        aria-hidden="true"
      />
    )}

    {/* ── Sidebar ── */}
    <aside className={`sidebar${isMobile ? (mobileSidebarOpen ? ' sidebar-open-mobile' : ' sidebar-hidden-mobile') : (sidebarCollapsed ? ' sidebar-collapsed-desktop' : '')}`}>
      <div className="sidebar-top-row">
        <button className="brand" onClick={() => { setView('home'); setMobileSidebarOpen(false) }}>
          <span className="brand-mark">A</span><span>ATELIER</span>
        </button>
        <button className="sidebar-mobile-close" onClick={() => setMobileSidebarOpen(false)} aria-label="Close navigation">✕</button>
      </div>
      <nav>
        {nav.map(([id, icon, label]) => (
          <button
            key={id}
            title={label}
            aria-label={label}
            className={`nav-item ${view === id ? 'active' : ''}`}
            onClick={() => { setView(id); setMobileSidebarOpen(false) }}
          >
            <Icon>{icon}</Icon>{label}{id === 'new' && <span className="nav-spark">✦</span>}
          </button>
        ))}
      </nav>
      <div className="sidebar-bottom">
        <SidebarUserMenu userName={userName} userEmail={userEmail} theme={theme} setTheme={setTheme} />
      </div>
    </aside>

    {/* Desktop collapse toggle */}
    {!isMobile && (
      <button
        className="sidebar-toggle"
        onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
        aria-label={sidebarCollapsed ? 'Expand navigation' : 'Collapse navigation'}
      >
        {sidebarCollapsed ? '›' : '‹'}
      </button>
    )}
    <main className="main-area">
      {notice && <div className={`toast ${notice.type}`}><span>{notice.type === 'success' ? '✓' : notice.type === 'error' ? '!' : '✦'}</span>{notice.message}</div>}
      {view === 'home' && <Home userName={userName} onCreate={() => setView('new')} onOpen={p => { setPrompt(p.title); setView('new') }} />}
      {view === 'new' && <CreateView {...{ contentType, setContentType, prompt, setPrompt, config, setConfig, typeMeta, createOutline, busy, onBack: () => setView('home') }} />}
      {view === 'outline' && <OutlineView project={project} slides={slides} busy={busy} onSave={saveOutline} onGenerate={makeContent} onBack={() => setView('new')} />}
      {view === 'editor' && <EditorView project={project} blocks={blocks} activeBlock={activeBlock} setActiveBlock={setActiveBlock} onUpdate={updateBlock} onExport={exportProject} exporting={exporting} onBack={() => setView('outline')} />}
      {view === 'images' && <ImageStudio imagePrompt={imagePrompt} setImagePrompt={setImagePrompt} onGenerate={makeImage} busy={busy} />}
      {view === 'library' && <Library onCreate={() => setView('new')} />}
    </main>
  </div>
}

function useNow() {
  const [now, setNow] = React.useState(new Date())
  React.useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 60000)
    return () => clearInterval(id)
  }, [])
  return now
}

function getGreeting(date) {
  const h = date.getHours()
  if (h >= 5 && h < 12) return 'Good morning'
  if (h === 12) return 'Good noon'
  if (h >= 12 && h < 17) return 'Good afternoon'
  if (h >= 17 && h < 21) return 'Good evening'
  return 'Good night'
}

function formatDate(date) {
  return date.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' }).toUpperCase()
}

function Home({ userName, onCreate, onOpen }) {
  const now = useNow()
  const greeting = getGreeting(now)
  const dateLabel = formatDate(now)
  const displayName = userName || 'there'
  return <section className="page home-page"><header className="topbar"><div><p className="eyebrow">{dateLabel}</p><h1>{greeting}, {displayName}.</h1></div><button className="icon-button">⌘ K</button></header><section className="hero-card"><div><span className="eyebrow light">YOUR CREATIVE WORKSPACE</span><h2>Bring your next idea<br />to life.</h2><p>Make a polished presentation, page, document, or visual—starting with just a thought.</p><button className="primary-button" onClick={onCreate}>Create something <span>→</span></button></div><div className="hero-orb"><i></i><b>✦</b></div></section><div className="section-heading"><div><h2>Recent work</h2><p>Pick up where you left off.</p></div><button className="text-button">View all <span>→</span></button></div><div className="project-grid">{sampleProjects.map(p => <button className="project-card" key={p.id} onClick={() => onOpen(p)}><div className={`project-visual ${p.colour}`}><span className="mini-lines"><i></i><i></i><i></i></span><b>{p.type === 'Social post' ? '01' : '✦'}</b></div><div className="project-meta"><div><h3>{p.title}</h3><p>{p.type}</p></div><time>{p.time}</time></div></button>)}</div></section>
}

function CreateView({ contentType, setContentType, prompt, setPrompt, config, setConfig, typeMeta, createOutline, busy, onBack }) { return <section className="page create-page"><header className="creation-header"><button className="back-button" onClick={onBack}>← Back</button><span className="eyebrow">NEW CREATION</span></header><div className="creation-body"><div><h1>What are we making?</h1><p className="lede">Start with an idea. Atelier will help you build the rest.</p><label className="prompt-box"><textarea value={prompt} onChange={e => setPrompt(e.target.value)} placeholder="Describe what you want to create…" autoFocus /><span>⌘ ↵ to generate</span></label><div className="type-grid">{CONTENT_TYPES.map(type => <button key={type.id} className={`type-card ${contentType === type.id ? 'selected' : ''}`} onClick={() => setContentType(type.id)}><Icon>{type.icon}</Icon><span><b>{type.label}</b><small>{type.detail}</small></span><em>✓</em></button>)}</div></div><aside className="settings-panel"><div className="settings-title"><span>⚙</span><div><b>Shape the output</b><small>These can be refined later.</small></div></div><Setting label={typeMeta.countLabel} control={<div className="stepper"><button onClick={() => setConfig({ ...config, [typeMeta.countKey]: Math.max(1, (config[typeMeta.countKey] || 1) - 1) })}>−</button><b>{config[typeMeta.countKey]}</b><button onClick={() => setConfig({ ...config, [typeMeta.countKey]: (config[typeMeta.countKey] || 1) + 1 })}>+</button></div>} /><Setting label={typeMeta.secondaryLabel} control={<select value={config[typeMeta.secondaryKey]} onChange={e => setConfig({ ...config, [typeMeta.secondaryKey]: e.target.value })}>{typeMeta.options.map(o => <option key={o}>{o}</option>)}</select>} /><Setting label="Language" control={<select value={config.language || 'English'} onChange={e => setConfig({ ...config, language: e.target.value })}><option>English</option><option>Spanish</option><option>French</option><option>German</option></select>} /><button className="primary-button full" onClick={createOutline} disabled={busy}>{busy ? <span className="spinner" /> : 'Generate outline'} <span>→</span></button><p className="settings-note">You’ll review the structure before anything is fully created.</p></aside></div></section> }

function Setting({ label, control }) { return <label className="setting"><span>{label}</span>{control}</label> }

function OutlineView({ project, slides, busy, onSave, onGenerate, onBack }) { const [items, setItems] = useState(slides); useEffect(() => setItems(slides), [slides]); const updateItem = (index, field, value) => setItems(items.map((item, i) => i === index ? { ...item, [field]: value } : item)); return <section className="page outline-page"><header className="editor-topbar"><button className="back-button" onClick={onBack}>← Back</button><div className="crumb"><span>CREATE</span><b>Outline review</b></div><div className="top-actions"><button className="ghost-button" onClick={() => onSave(items)} disabled={busy}>Save draft</button><button className="primary-button compact" onClick={onGenerate} disabled={busy}>{busy ? <span className="spinner" /> : 'Generate content'} <span>→</span></button></div></header><div className="outline-layout"><section className="outline-main"><div className="outline-intro"><span className="badge">STEP 1 OF 2</span><h1>Shape the story.</h1><p>Review the flow before we write and design every detail.</p></div><div className="document-title"><span>✦</span><input value={project?.outline?.title || ''} readOnly /></div>{items.map((slide, index) => <article className="outline-card" key={slide.id || index}><div className="slide-number">{String(index + 1).padStart(2, '0')}</div><div className="outline-fields"><input className="slide-heading" value={slide.heading || ''} onChange={e => updateItem(index, 'heading', e.target.value)} /><textarea value={(slide.bullets || []).join('\n')} onChange={e => updateItem(index, 'bullets', e.target.value.split('\n').filter(Boolean))} /></div><button className="more-button">•••</button></article>)}<button className="add-outline" onClick={() => setItems([...items, { id: `slide-${items.length + 1}`, heading: 'A new idea', bullets: ['Add your key point'] }])}>+ Add a section</button></section><aside className="outline-aside"><div className="aside-card"><span className="aside-icon">◈</span><h3>Make it yours</h3><p>Set the writing detail, visual direction, and image style for your final canvas.</p><div className="theme-dots"><i></i><i></i><i></i><i></i><i></i></div><button className="ghost-button full">Open style settings</button></div><div className="outline-tip"><span>✦</span><p><b>A lighter first pass</b> keeps your project flexible. You can edit every piece once it’s built.</p></div></aside></div></section> }

function EditorView({ project, blocks, activeBlock, setActiveBlock, onUpdate, onExport, exporting, onBack }) { const selected = blocks.find(b => b.id === activeBlock) || blocks[0]; return <section className="editor-page"><header className="editor-topbar"><div className="crumb"><button className="back-button" onClick={onBack}>← Back</button><span>PROJECTS</span><b>{project?.outline?.title || 'Untitled project'}</b><span className="saved">● Saved</span></div><div className="top-actions"><button className="ghost-button">Share</button><div className="export-menu"><button className="primary-button compact" disabled={exporting} onClick={() => onExport(project?.contentType === 'presentation' ? 'pptx' : 'pdf')}>{exporting ? <span className="spinner" /> : 'Export'} <span>↓</span></button></div></div></header><div className="editor-layout"><aside className="block-rail"><div className="rail-title"><b>Pages</b><button>+</button></div>{blocks.map((block, index) => <button className={`page-thumb ${block.id === selected?.id ? 'current' : ''}`} onClick={() => setActiveBlock(block.id)} key={block.id}><span>{index + 1}</span><div><i></i><i></i><i></i></div></button>)}</aside><section className="canvas-wrap"><div className="canvas-toolbar"><button>↶</button><button>↷</button><span></span><button>−</button><b>100%</b><button>+</button></div><article className="canvas">{selected ? <BlockPreview block={selected} /> : <div className="empty-canvas"><span>✦</span><h2>Your content will appear here</h2><p>Return to the outline to generate your first canvas.</p></div>}</article></section><aside className="inspector">{selected ? <Inspector block={selected} onUpdate={onUpdate} /> : <div className="inspector-empty">Select a page to start editing.</div>}</aside></div></section> }

function BlockPreview({ block }) { const c = block.content || {}; if (block.type === 'heading') return <div className="block-preview heading-preview"><small>ATELIER</small><h1>{c.heading || 'Untitled heading'}</h1><p>{c.body}</p><div className="gradient-blob"></div></div>; if (block.type === 'bullet-list') return <div className="block-preview bullets-preview"><span className="preview-label">KEY IDEA</span><h2>{c.heading || 'A strong section heading'}</h2><ul>{(c.bullets || ['Your content appears here', 'Built for clarity and momentum', 'Easy to edit and refine']).map((b, i) => <li key={i}>{b}</li>)}</ul><div className="abstract-art"><i></i><i></i><i></i></div></div>; return <div className="block-preview text-preview"><span className="preview-label">{block.type || 'CONTENT'}</span><h2>{c.heading || 'A thoughtful detail'}</h2><p>{c.body || 'This content block is ready for your words. Use the inspector to make it precise, clear, and uniquely yours.'}</p><div className="text-rule"></div><p className="small-copy">Thoughtful tools for turning ideas into work you are proud to share.</p></div> }

function Inspector({ block, onUpdate }) { const c = block.content || {}; const [tab, setTab] = useState('content'); return <div><div className="inspector-heading"><b>Inspector</b><button>×</button></div><div className="tabs"><button className={tab === 'content' ? 'active' : ''} onClick={() => setTab('content')}>Content</button><button className={tab === 'design' ? 'active' : ''} onClick={() => setTab('design')}>Design</button></div>{tab === 'content' ? <div className="field-stack"><label>EYEBROW<input value={block.type?.toUpperCase()} readOnly /></label><label>HEADING<textarea value={c.heading || ''} onChange={e => onUpdate(block, { heading: e.target.value })} /></label>{block.type === 'bullet-list' ? <label>KEY POINTS<textarea className="bullets-input" value={(c.bullets || []).join('\n')} onChange={e => onUpdate(block, { bullets: e.target.value.split('\n').filter(Boolean) })} /></label> : <label>BODY<textarea value={c.body || ''} onChange={e => onUpdate(block, { body: e.target.value })} /></label>}<button className="add-outline">+ Add content</button></div> : <div className="field-stack"><label>LAYOUT<select><option>Centered</option><option>Left aligned</option><option>Image split</option></select></label><label>BACKGROUND<div className="colour-row"><i className="selected-colour"></i><i></i><i></i><i></i><i></i></div></label><label>TEXT ALIGNMENT<div className="align-group"><button className="active">≡</button><button>☰</button><button>≣</button></div></label></div>}</div> }

function ImageStudio({ imagePrompt, setImagePrompt, onGenerate, busy }) {
  const [activeStyle, setActiveStyle] = React.useState('Illustration')
  const [generatedImages, setGeneratedImages] = React.useState([])
  const [aspectRatio, setAspectRatio] = React.useState('16:9')

  const STYLES = ['Illustration', 'Photo', 'Abstract', '3D render', 'Watercolour', 'Minimal']
  const RATIOS = ['16:9', '1:1', '4:5', '9:16']

  async function handleGenerate() {
    if (!imagePrompt.trim()) return
    await onGenerate()
    setGeneratedImages(prev => [{ id: Date.now(), prompt: imagePrompt, style: activeStyle, ratio: aspectRatio }, ...prev.slice(0, 7)])
  }

  const EXAMPLES = [
    'A sunlit editorial photograph of a quiet, plant-filled reading room, warm terracotta details.',
    'A minimal isometric diagram showing a product funnel, flat design, indigo and gold palette.',
    'An abstract watercolour splash in coral and teal, high contrast, editorial feel.',
  ]

  return (
    <section className="page image-page">
      <header className="topbar">
        <div>
          <p className="eyebrow">IMAGE STUDIO</p>
          <h1>Make a visual that fits.</h1>
        </div>
      </header>

      <div className="image-layout">
        <section className="image-maker">
          <label className="prompt-box">
            <textarea
              value={imagePrompt}
              onChange={e => setImagePrompt(e.target.value)}
              placeholder="Describe an image you want to create…"
              onKeyDown={e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleGenerate() }}
            />
            <span>⌘ ↵ to generate</span>
          </label>

          <p className="image-section-label">Style</p>
          <div className="chip-row">
            {STYLES.map(s => (
              <button key={s} className={`chip ${activeStyle === s ? 'active' : ''}`} onClick={() => setActiveStyle(s)}>{s}</button>
            ))}
          </div>

          <p className="image-section-label">Aspect ratio</p>
          <div className="chip-row">
            {RATIOS.map(r => (
              <button key={r} className={`chip chip-ratio ${aspectRatio === r ? 'active' : ''}`} onClick={() => setAspectRatio(r)}>{r}</button>
            ))}
          </div>

          <button className="image-generate-btn" onClick={handleGenerate} disabled={busy || !imagePrompt.trim()}>
            {busy ? <span className="spinner" /> : <span className="image-btn-icon">✦</span>}
            {busy ? 'Generating…' : 'Generate image'}
          </button>

          {generatedImages.length > 0 && (
            <div className="image-gallery">
              <p className="image-section-label">Generated</p>
              <div className="image-gallery-grid">
                {generatedImages.map(img => (
                  <div key={img.id} className="image-gallery-card">
                    <div className="image-gallery-placeholder"><span>✦</span><small>{img.style}</small></div>
                    <p className="image-gallery-caption">{img.prompt.slice(0, 48)}{img.prompt.length > 48 ? '…' : ''}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>

        <aside className="image-tip">
          <span className="image-tip-icon">✦</span>
          <h3>Images with intent</h3>
          <p>Describe the subject, mood, lighting, composition, and visual style. The more specific you are, the better the result.</p>
          <p className="image-section-label image-section-label-mt">Example prompts</p>
          <div className="image-examples">
            {EXAMPLES.map((ex, i) => (
              <button key={i} className="image-example-btn" onClick={() => setImagePrompt(ex)}>
                <span className="image-example-num">0{i + 1}</span>
                <span>{ex}</span>
              </button>
            ))}
          </div>
        </aside>
      </div>
    </section>
  )
}


function Library({ onCreate }) {
  const [filter, setFilter] = useState('All work')

  const FILTERS = ['All work', 'Presentations', 'Documents', 'Social posts', 'Graphics', 'Web pages']

  // Map filter label → project type string
  const TYPE_MAP = {
    'Presentations': 'Presentation',
    'Documents':     'Document',
    'Social posts':  'Social post',
    'Graphics':      'Graphic',
    'Web pages':     'Web page',
  }

  const visible = filter === 'All work'
    ? sampleProjects
    : sampleProjects.filter(p => p.type === TYPE_MAP[filter])

  return (
    <section className="page library-page">
      <header className="topbar">
        <div>
          <p className="eyebrow">LIBRARY</p>
          <h1>Your creative library.</h1>
        </div>
        <button className="primary-button compact" onClick={onCreate}>+ New project</button>
      </header>

      <div className="library-filters">
        {FILTERS.map(f => (
          <button
            key={f}
            className={filter === f ? 'active' : ''}
            onClick={() => setFilter(f)}
          >
            {f}
            {f !== 'All work' && (
              <span className="library-filter-count">
                {sampleProjects.filter(p => p.type === TYPE_MAP[f]).length}
              </span>
            )}
          </button>
        ))}
      </div>

      {visible.length === 0 ? (
        <div className="library-empty">
          <span>✦</span>
          <h3>No {filter.toLowerCase()} yet</h3>
          <p>Start a new project and it will appear here.</p>
          <button className="primary-button" onClick={onCreate}>Create one <span>→</span></button>
        </div>
      ) : (
        <div className="project-grid">
          {visible.map(p => (
            <div className="project-card" key={p.id}>
              <div className={`project-visual ${p.colour}`}>
                <span className="mini-lines"><i/><i/><i/></span>
                <b>{p.type === 'Social post' ? '01' : '✦'}</b>
              </div>
              <div className="project-meta">
                <div><h3>{p.title}</h3><p>{p.type}</p></div>
                <time>{p.time}</time>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}

createRoot(document.getElementById('root')).render(<PublicRouter />)
