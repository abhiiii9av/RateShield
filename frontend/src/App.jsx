import { useEffect, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";
const DASHBOARD_PATH = "/analytics/dashboard-data";

function formatDateTime(value) {
  if (!value) return "n/a";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function getRiskTone(riskLevel) {
  if (riskLevel === "high") return "danger";
  if (riskLevel === "medium") return "warn";
  return "safe";
}

function SummaryCard({ label, value, subtext }) {
  return (
    <article className="summary-card">
      <span className="summary-label">{label}</span>
      <strong className="summary-value">{value}</strong>
      <p className="summary-subtext">{subtext}</p>
    </article>
  );
}

function DonutChart({ blockRate, allowedRequests, blockedRequests }) {
  const angle = Math.max(0, Math.min(360, (blockRate / 100) * 360));
  const chartStyle = {
    background: `conic-gradient(var(--danger) 0deg ${angle}deg, rgba(26, 93, 93, 0.14) ${angle}deg 360deg)`,
  };

  return (
    <section className="panel hero-chart">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">Traffic Mix</span>
          <h2>Allowed vs blocked</h2>
        </div>
      </div>
      <div className="donut-layout">
        <div className="donut-shell" style={chartStyle}>
          <div className="donut-core">
            <strong>{blockRate}%</strong>
            <span>blocked</span>
          </div>
        </div>
        <div className="legend-list">
          <div className="legend-row">
            <div className="legend-label">
              <span className="legend-dot allowed" />
              Allowed Requests
            </div>
            <strong>{allowedRequests}</strong>
          </div>
          <div className="legend-row">
            <div className="legend-label">
              <span className="legend-dot blocked" />
              Blocked Requests
            </div>
            <strong>{blockedRequests}</strong>
          </div>
        </div>
      </div>
    </section>
  );
}

function HorizontalBars({ title, eyebrow, subtitle, items, maxValue, barKey, valueKey, detailRenderer, tone }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">{eyebrow}</span>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
      </div>
      <div className="bar-stack">
        {items.length === 0 ? (
          <p className="empty-state">No data yet.</p>
        ) : (
          items.map((item) => {
            const value = item[valueKey];
            const width = maxValue ? Math.max(12, Math.round((value / maxValue) * 100)) : 12;
            return (
              <div className="bar-item" key={item[barKey]}>
                <div className="bar-copy">
                  <span className="bar-title">{item[barKey]}</span>
                  <span className="bar-meta">{detailRenderer(item)}</span>
                </div>
                <div className="bar-track">
                  <div className={`bar-fill ${tone}`} style={{ width: `${width}%` }} />
                </div>
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}

function EndpointTable({ endpoints }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">Endpoint Breakdown</span>
          <h2>Top endpoints</h2>
          <p>Where most traffic and most blocking is happening.</p>
        </div>
      </div>
      {endpoints.length === 0 ? (
        <p className="empty-state">No endpoint activity yet.</p>
      ) : (
        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Endpoint</th>
                <th>Total</th>
                <th>Blocked</th>
                <th>Block Rate</th>
              </tr>
            </thead>
            <tbody>
              {endpoints.map((item) => (
                <tr key={item.endpoint}>
                  <td>{item.endpoint}</td>
                  <td>{item.total_requests}</td>
                  <td>{item.blocked_requests}</td>
                  <td>{item.block_rate}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

function RecentBlocksTable({ rows }) {
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <span className="eyebrow">Recent Enforcement</span>
          <h2>Recent blocks</h2>
          <p>Latest denied requests with reason and current risk context.</p>
        </div>
      </div>
      {rows.length === 0 ? (
        <p className="empty-state">No blocked activity yet.</p>
      ) : (
        <div className="table-shell">
          <table>
            <thead>
              <tr>
                <th>Identifier</th>
                <th>Endpoint</th>
                <th>Reason</th>
                <th>Abuse Score</th>
                <th>Risk</th>
                <th>Created At</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((item, index) => (
                <tr key={`${item.identifier}-${item.endpoint}-${index}`}>
                  <td>{item.identifier}</td>
                  <td>{item.endpoint}</td>
                  <td><span className="pill">{item.reason}</span></td>
                  <td>{item.abuse_score ?? "n/a"}</td>
                  <td>
                    <span className={`risk-badge ${getRiskTone(item.risk_level)}`}>
                      {item.risk_level ?? "unknown"}
                    </span>
                  </td>
                  <td>{formatDateTime(item.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

async function fetchJson(path) {
  const response = await fetch(`${API_BASE_URL}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed for ${path} with ${response.status}`);
  }
  return response.json();
}

export default function App() {
  const [data, setData] = useState({
    summary: null,
    recentBlocks: [],
    topEndpoints: [],
    topBlockedIdentifiers: [],
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  async function loadDashboard(isManualRefresh = false) {
    if (!isManualRefresh) {
      setLoading(true);
    }
    setError("");

    try {
      const payload = await fetchJson(DASHBOARD_PATH);
      setData({
        summary: payload.summary,
        recentBlocks: payload.recent_blocks,
        topEndpoints: payload.top_endpoints,
        topBlockedIdentifiers: payload.top_blocked_identifiers,
      });
      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dashboard data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();

    const timer = window.setInterval(() => {
      loadDashboard(true);
    }, 60000);

    return () => {
      window.clearInterval(timer);
    };
  }, []);

  const summary = data.summary ?? {
    total_requests: 0,
    allowed_requests: 0,
    blocked_requests: 0,
    block_rate: 0,
    average_abuse_score: 0,
  };

  const topEndpointMax = Math.max(...data.topEndpoints.map((item) => item.total_requests), 0);
  const topIdentifierMax = Math.max(...data.topBlockedIdentifiers.map((item) => item.blocked_count), 0);

  return (
    <main className="app-shell">
      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow">RateShield Dashboard</span>
          <h1>Dedicated analytics frontend for backend abuse monitoring.</h1>
          <p>
            This dashboard pulls from your FastAPI analytics endpoints and gives you a live view
            of traffic volume, enforcement activity, and the identifiers creating the most risk.
          </p>
          <div className="hero-actions">
            <button className="primary-button" type="button" onClick={() => loadDashboard(true)}>
              Refresh now
            </button>
            <span className="last-updated">
              {lastUpdated ? `Last updated at ${lastUpdated}` : "Waiting for first sync"}
            </span>
          </div>
        </div>
        <DonutChart
          blockRate={summary.block_rate}
          allowedRequests={summary.allowed_requests}
          blockedRequests={summary.blocked_requests}
        />
      </section>

      {error ? <div className="banner error">{error}</div> : null}
      {loading ? <div className="banner">Loading dashboard data...</div> : null}

      <section className="summary-grid">
        <SummaryCard
          label="Total Requests"
          value={summary.total_requests}
          subtext="All requests logged by RateShield so far."
        />
        <SummaryCard
          label="Allowed Requests"
          value={summary.allowed_requests}
          subtext="Requests that passed both rate limiting and abuse checks."
        />
        <SummaryCard
          label="Blocked Requests"
          value={summary.blocked_requests}
          subtext="Requests denied by limits, temporary blocking, or abuse scoring."
        />
        <SummaryCard
          label="Average Abuse Score"
          value={summary.average_abuse_score}
          subtext="Average abuse score snapshot stored in request logs."
        />
      </section>

      <section className="panel-grid">
        <HorizontalBars
          title="Top endpoints by traffic"
          eyebrow="Traffic Hotspots"
          subtitle="Endpoints sorted by total observed request volume."
          items={data.topEndpoints.slice(0, 6)}
          maxValue={topEndpointMax}
          barKey="endpoint"
          valueKey="total_requests"
          detailRenderer={(item) => `${item.total_requests} total • ${item.block_rate}% blocked`}
          tone="teal"
        />
        <HorizontalBars
          title="Most blocked identifiers"
          eyebrow="Suspicious Sources"
          subtitle="Identifiers generating the most blocked traffic."
          items={data.topBlockedIdentifiers.slice(0, 6)}
          maxValue={topIdentifierMax}
          barKey="identifier"
          valueKey="blocked_count"
          detailRenderer={(item) => `${item.blocked_count} blocks • max score ${item.max_abuse_score ?? "n/a"}`}
          tone="amber"
        />
      </section>

      <section className="panel-grid">
        <EndpointTable endpoints={data.topEndpoints.slice(0, 10)} />
        <RecentBlocksTable rows={data.recentBlocks.slice(0, 10)} />
      </section>
    </main>
  );
}
