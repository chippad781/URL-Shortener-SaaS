import { useParams, Link } from "react-router-dom";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  BarChart, Bar, Cell,
} from "recharts";
import Navbar from "../../components/layout/Navbar";
import { Card, Spinner, Badge } from "../../components/ui";
import { useURLAnalytics } from "../../hooks/useAnalytics";

const COLORS = ["#4f46e5", "#7c3aed", "#2563eb", "#0891b2", "#059669"];

export default function AnalyticsPage() {
  const { urlId } = useParams();
  const { data, loading, error } = useURLAnalytics(urlId);

  return (
    <div style={{ minHeight: "100vh", background: "var(--color-bg)" }}>
      <Navbar />

      <main style={{ maxWidth: "1000px", margin: "0 auto", padding: "32px 24px" }}>
        <div style={{ marginBottom: "24px" }}>
          <Link
            to="/dashboard"
            style={{ fontSize: "13px", color: "var(--color-text-muted)" }}
          >
            ← Back to dashboard
          </Link>
        </div>

        {loading ? (
          <Spinner />
        ) : error ? (
          <div style={{ color: "var(--color-danger)" }}>{error}</div>
        ) : !data ? null : (
          <>
            {/* Header */}
            <div style={{ marginBottom: "28px" }}>
              <h1 style={{ fontSize: "22px", fontWeight: 700 }}>
                /{data.short_code}
              </h1>
              <p
                style={{
                  fontSize: "13px",
                  color: "var(--color-text-muted)",
                  marginTop: "4px",
                  wordBreak: "break-all",
                }}
              >
                {data.original_url}
              </p>
            </div>

            {/* Top metrics */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))",
                gap: "16px",
                marginBottom: "28px",
              }}
            >
              <MetricCard label="Total clicks" value={data.total_clicks} />
              <MetricCard
                label="Last clicked"
                value={
                  data.last_accessed
                    ? new Date(data.last_accessed).toLocaleDateString()
                    : "Never"
                }
              />
              <MetricCard label="Countries" value={data.countries?.length ?? 0} />
              <MetricCard label="Browsers" value={data.browsers?.length ?? 0} />
            </div>

            {/* Daily clicks chart */}
            <Card style={{ marginBottom: "20px" }}>
              <h2 style={{ fontSize: "15px", fontWeight: 600, marginBottom: "16px" }}>
                Clicks over time
              </h2>
              {data.daily_clicks?.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <LineChart data={data.daily_clicks}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                    <XAxis
                      dataKey="date"
                      tick={{ fontSize: 11, fill: "var(--color-text-muted)" }}
                    />
                    <YAxis tick={{ fontSize: 11, fill: "var(--color-text-muted)" }} />
                    <Tooltip
                      contentStyle={{
                        background: "var(--color-surface)",
                        border: "1px solid var(--color-border)",
                        borderRadius: "8px",
                        fontSize: "13px",
                      }}
                    />
                    <Line
                      type="monotone"
                      dataKey="count"
                      stroke="#4f46e5"
                      strokeWidth={2}
                      dot={false}
                      activeDot={{ r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <p style={{ color: "var(--color-text-muted)", fontSize: "14px" }}>
                  No click data yet.
                </p>
              )}
            </Card>

            {/* Breakdown row */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
                gap: "16px",
              }}
            >
              <BreakdownCard title="Browsers" items={data.browsers} keyField="browser" />
              <BreakdownCard title="Devices" items={data.devices} keyField="device_type" />
              <BreakdownCard title="Countries" items={data.countries} keyField="country" />
            </div>
          </>
        )}
      </main>
    </div>
  );
}

function MetricCard({ label, value }) {
  return (
    <Card style={{ textAlign: "center" }}>
      <div style={{ fontSize: "26px", fontWeight: 700, color: "var(--color-primary)" }}>
        {value}
      </div>
      <div
        style={{
          fontSize: "11px",
          color: "var(--color-text-muted)",
          marginTop: "4px",
          textTransform: "uppercase",
          letterSpacing: "0.05em",
        }}
      >
        {label}
      </div>
    </Card>
  );
}

function BreakdownCard({ title, items = [], keyField }) {
  if (!items.length)
    return (
      <Card>
        <h3 style={{ fontSize: "14px", fontWeight: 600, marginBottom: "12px" }}>{title}</h3>
        <p style={{ fontSize: "13px", color: "var(--color-text-muted)" }}>No data yet.</p>
      </Card>
    );

  const max = Math.max(...items.map((i) => i.count));

  return (
    <Card>
      <h3 style={{ fontSize: "14px", fontWeight: 600, marginBottom: "14px" }}>{title}</h3>
      <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
        {items.map((item, idx) => (
          <div key={item[keyField]}>
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                fontSize: "13px",
                marginBottom: "3px",
              }}
            >
              <span style={{ color: "var(--color-text)" }}>{item[keyField] || "Unknown"}</span>
              <span style={{ color: "var(--color-text-muted)", fontWeight: 500 }}>
                {item.count}
              </span>
            </div>
            <div
              style={{
                height: "4px",
                background: "var(--color-border)",
                borderRadius: "2px",
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  height: "100%",
                  width: `${(item.count / max) * 100}%`,
                  background: COLORS[idx % COLORS.length],
                  borderRadius: "2px",
                  transition: "width 0.4s ease",
                }}
              />
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}
