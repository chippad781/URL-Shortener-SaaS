import { useState } from "react";
import Navbar from "../../components/layout/Navbar";
import CreateURLForm from "../../components/forms/CreateURLForm";
import EditURLModal from "../../components/forms/EditURLModal";
import URLRow from "../../components/ui/URLRow";
import { Spinner, Card } from "../../components/ui";
import { useUrls } from "../../hooks/useUrls";
import { useTopUrls } from "../../hooks/useAnalytics";

export default function DashboardPage() {
  const { urls, loading, error, pagination, createUrl, updateUrl, deleteUrl } = useUrls();
  const { data: topUrls } = useTopUrls(5);
  const [editingUrl, setEditingUrl] = useState(null);

  return (
    <div style={{ minHeight: "100vh", background: "var(--color-bg)" }}>
      <Navbar />

      <main style={{ maxWidth: "1100px", margin: "0 auto", padding: "32px 24px" }}>
        {/* Stats row */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))",
            gap: "16px",
            marginBottom: "28px",
          }}
        >
          <StatCard label="Total links" value={pagination.count} />
          <StatCard
            label="Active links"
            value={urls.filter((u) => u.is_active && !u.is_expired).length}
          />
          <StatCard
            label="Total clicks"
            value={urls.reduce((acc, u) => acc + (u.click_count || 0), 0)}
          />
          <StatCard
            label="Top link clicks"
            value={topUrls[0]?.click_count ?? 0}
          />
        </div>

        {/* Create form */}
        <CreateURLForm onSuccess={createUrl} />

        {/* URL table */}
        <Card style={{ padding: 0, overflow: "hidden" }}>
          <div
            style={{
              padding: "16px 20px",
              borderBottom: "1px solid var(--color-border)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h2 style={{ fontSize: "15px", fontWeight: 600 }}>
              Your links{" "}
              <span
                style={{
                  fontSize: "12px",
                  fontWeight: 400,
                  color: "var(--color-text-muted)",
                }}
              >
                ({pagination.count})
              </span>
            </h2>
          </div>

          {loading ? (
            <Spinner />
          ) : error ? (
            <div style={{ padding: "20px", color: "var(--color-danger)", fontSize: "14px" }}>
              {error}
            </div>
          ) : urls.length === 0 ? (
            <div
              style={{
                padding: "48px",
                textAlign: "center",
                color: "var(--color-text-muted)",
                fontSize: "14px",
              }}
            >
              No links yet. Create your first short link above.
            </div>
          ) : (
            <div style={{ overflowX: "auto" }}>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr style={{ background: "var(--color-bg)", fontSize: "12px", textTransform: "uppercase", letterSpacing: "0.05em", color: "var(--color-text-muted)" }}>
                    <th style={{ padding: "10px 16px", textAlign: "left", fontWeight: 500 }}>Link</th>
                    <th style={{ padding: "10px 16px", textAlign: "center", fontWeight: 500 }}>Status</th>
                    <th style={{ padding: "10px 16px", textAlign: "right", fontWeight: 500 }}>Clicks</th>
                    <th style={{ padding: "10px 16px", textAlign: "right", fontWeight: 500 }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {urls.map((url) => (
                    <URLRow
                      key={url.id}
                      url={url}
                      onEdit={setEditingUrl}
                      onDelete={deleteUrl}
                    />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </main>

      {editingUrl && (
        <EditURLModal
          url={editingUrl}
          onSave={updateUrl}
          onClose={() => setEditingUrl(null)}
        />
      )}
    </div>
  );
}

function StatCard({ label, value }) {
  return (
    <Card style={{ textAlign: "center" }}>
      <div
        style={{
          fontSize: "28px",
          fontWeight: 700,
          color: "var(--color-primary)",
          lineHeight: 1,
        }}
      >
        {value}
      </div>
      <div
        style={{
          fontSize: "12px",
          color: "var(--color-text-muted)",
          marginTop: "6px",
          textTransform: "uppercase",
          letterSpacing: "0.05em",
        }}
      >
        {label}
      </div>
    </Card>
  );
}
