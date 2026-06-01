import { useState } from "react";
import { Button, Input, Alert, Card } from "../ui";

export default function CreateURLForm({ onSuccess }) {
  const [form, setForm] = useState({ original_url: "", custom_alias: "", expires_at: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = { original_url: form.original_url };
      if (form.custom_alias.trim()) payload.custom_alias = form.custom_alias.trim();
      if (form.expires_at) payload.expires_at = new Date(form.expires_at).toISOString();
      await onSuccess(payload);
      setForm({ original_url: "", custom_alias: "", expires_at: "" });
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to create URL");
    } finally {
      setLoading(false);
    }
  };

  const set = (key) => (e) => setForm((p) => ({ ...p, [key]: e.target.value }));

  return (
    <Card style={{ marginBottom: "24px" }}>
      <h2 style={{ fontSize: "16px", fontWeight: 600, marginBottom: "16px" }}>
        Shorten a URL
      </h2>
      <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
        {error && <Alert type="error">{error}</Alert>}

        <div style={{ display: "flex", gap: "10px" }}>
          <input
            type="url"
            placeholder="https://your-long-url.com/..."
            value={form.original_url}
            onChange={set("original_url")}
            required
            style={{ flex: 1 }}
          />
          <Button type="submit" loading={loading} style={{ whiteSpace: "nowrap" }}>
            Shorten
          </Button>
        </div>

        <button
          type="button"
          onClick={() => setShowAdvanced((p) => !p)}
          style={{
            background: "none",
            border: "none",
            color: "var(--color-text-muted)",
            fontSize: "12px",
            cursor: "pointer",
            textAlign: "left",
            padding: 0,
          }}
        >
          {showAdvanced ? "▲ Hide" : "▼ Show"} advanced options
        </button>

        {showAdvanced && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
            <Input
              label="Custom alias (optional)"
              type="text"
              placeholder="e.g. my-project"
              value={form.custom_alias}
              onChange={set("custom_alias")}
            />
            <Input
              label="Expires at (optional)"
              type="datetime-local"
              value={form.expires_at}
              onChange={set("expires_at")}
            />
          </div>
        )}
      </form>
    </Card>
  );
}
