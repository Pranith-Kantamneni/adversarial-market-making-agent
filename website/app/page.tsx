const metrics = [
  ["194.11", "mean PnL", "100 deterministic seeds"],
  ["95%", "bootstrap CI", "177.14 — 208.50"],
  ["0.27", "fill rate", "orders per tick"],
  ["50 / 95 / 99", "latency", "synthetic µs percentiles"],
];

const pillars = [
  ["01", "Observe", "Microprice, imbalance, signed flow, volatility, and markout become one live market state."],
  ["02", "Adapt", "Avellaneda–Stoikov reservation pricing meets toxicity-aware quoting and bounded online learning."],
  ["03", "Protect", "Every proposed order passes an independent risk gate for inventory, notional, fat-finger, drawdown, and rate limits."],
];

export default function Home() {
  return (
    <main>
      <nav className="nav shell">
        <a className="brand" href="#top"><span className="brand-mark">MM</span><span>Adversarial<br />Market Maker</span></a>
        <div className="nav-links"><a href="#system">System</a><a href="#evidence">Evidence</a><a href="#defense">Defense</a></div>
        <a className="nav-cta" href="https://github.com/Pranith-Kantamneni/adversarial-market-making-agent">View on GitHub <span>↗</span></a>
      </nav>

      <section className="hero shell" id="top">
        <div className="hero-copy">
          <p className="eyebrow"><span className="live-dot" /> Deterministic by design · Phase 4</p>
          <h1>Make the market.<br /><em>Survive the adversary.</em></h1>
          <p className="hero-lede">An adaptive market-making agent built for the Yubi Engineering Campus Challenge — with the exchange, strategy, risk layer, and evidence all visible.</p>
          <div className="hero-actions"><a className="button primary" href="#evidence">Explore the evidence <span>↓</span></a><a className="text-link" href="https://github.com/Pranith-Kantamneni/adversarial-market-making-agent">Read the source <span>↗</span></a></div>
        </div>
        <div className="hero-art" aria-label="Abstract market-making signal visualization">
          <div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="signal-core"><span>R</span><small>reservation<br />price</small></div>
          <div className="price-tag tag-top">ASK <strong>103</strong></div><div className="price-tag tag-bottom">BID <strong>98</strong></div>
          <div className="signal-line line-a" /><div className="signal-line line-b" /><div className="signal-line line-c" />
        </div>
      </section>

      <section className="metrics-band"><div className="shell metrics-grid">{metrics.map(([value, label, detail]) => <div className="metric" key={label}><strong>{value}</strong><span>{label}</span><small>{detail}</small></div>)}</div></section>

      <section className="section shell" id="system">
        <div className="section-heading"><p className="eyebrow">The operating loop</p><h2>One agent.<br /><em>Three disciplines.</em></h2><p>Good quotes are not enough. The agent must understand the book, adapt to flow, and know when not to trade.</p></div>
        <div className="pillar-grid">{pillars.map(([number, title, copy]) => <article className="pillar" key={number}><span className="pillar-number">{number}</span><h3>{title}</h3><p>{copy}</p><span className="pillar-arrow">↘</span></article>)}</div>
      </section>

      <section className="dark-panel" id="evidence"><div className="shell evidence-layout"><div><p className="eyebrow muted">Evidence, not vibes</p><h2>Built to be<br /><em>challenged.</em></h2><p className="panel-copy">The benchmark is deterministic, seeded, and explicit about its limits. Six ablations, a round-robin comparison, mutation sanity tests, and a clean submission audit keep the claims grounded.</p><a className="button light" href="https://github.com/Pranith-Kantamneni/adversarial-market-making-agent/blob/main/RUBRIC_SCORECARD.md">Read the scorecard <span>↗</span></a></div><div className="chart-card"><div className="chart-top"><span>Mean PnL by regime</span><small>100 seeds</small></div><div className="bars"><div className="bar-row"><span>calm</span><i style={{height: "88%"}} /><b>194</b></div><div className="bar-row"><span>volatile</span><i style={{height: "63%"}} /><b>139</b></div><div className="bar-row"><span>trending</span><i style={{height: "72%"}} /><b>158</b></div><div className="bar-row"><span>jump</span><i style={{height: "46%"}} /><b>101</b></div><div className="bar-row"><span>drought</span><i style={{height: "79%"}} /><b>174</b></div></div><div className="chart-foot"><span>95% bootstrap interval</span><strong>177.14 — 208.50</strong></div></div></div></section>

      <section className="section shell defense" id="defense"><div className="defense-copy"><p className="eyebrow">Technical defense</p><h2>Explainable<br /><em>under pressure.</em></h2><p>Every important decision has a named signal, a bounded update, or a test behind it. The defense document answers the questions a skeptical judge will ask.</p><a className="text-link" href="https://github.com/Pranith-Kantamneni/adversarial-market-making-agent/blob/main/DEFENSE.md">Open the 25-question defense <span>↗</span></a></div><div className="quote-card"><span className="quote-mark">“</span><p>Persistent informed flow can move the mid after fills faster than learning adapts.</p><small>— known limitation, documented honestly</small></div></section>

      <footer className="footer shell"><div className="brand"><span className="brand-mark">MM</span><span>Adversarial<br />Market Maker</span></div><p>Designed for the unknown agent.</p><a href="https://github.com/Pranith-Kantamneni/adversarial-market-making-agent">GitHub ↗</a></footer>
    </main>
  );
}
