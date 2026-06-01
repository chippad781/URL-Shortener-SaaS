import { useState } from "react";
import { Button, Input, Alert } from "../ui";

export default function EditURLModal({ url, onSave, onClose }) {
  const [form, setForm] = useState({
    original_url: url.original_url,
    custom_alias: url.short_code,
    is_active: url.is_active,
    expires_at: url.expires_at ? url.expires_at.slice(0, 16) : "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = {
        original_url: form.original_url,
        custom_alias: form.custom_alias !== url.short_code ? form.custom_alias : undefined,
        is_active: form.is_active,
        expires_at: form.expires_at ? new Date(form.expires_at).toISOString() : null,
      };
      await onSave(url.id, payload);
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || "Update failed");
    } finally {
      setLoading(false);
    }
  };

  const set = (key) => (e) =>
    setForm((p) => ({
      ...p,
      [key]: e.target.type === "checkbox" ? e.target.checked : e.target.value,
    }));

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(0,0,0,0.5)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 200,
        padding: "16px",
      }}
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div
        style={{
          background: "var(--color-surface)",
          borderRadius: "12px",
          padding: "24px",
          width: "100%",
          maxWidth: "460px",
          boxShadow: "0 20px 60px rgba(0,0,0,0.2)",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "20px",
          }}
        >
          <h2 style={{ fontSize: "17px", fontWeight: 600 }}>Edit link</h2>
          <button
            onClick={onClose}
            style={{
              background: "none",
              border: "none",
              fontSize: "20px",
              cursor: "pointer",
              color: "var(--color-text-muted)",
              lineHeight: 1,
            }}
          >
            ×
          </button>
        </div>

        <form
          onSubmit={handleSubmit}
          style={{ display: "flex", flexDirection: "column", gap: "14px" }}
        >
          {error && <Alert type="error">{error}</Alert>}

          <Input
            label="Destination URL"
            type="url"
            value={form.original_url}
            onChange={set("original_url")}
            required
          />
          <Input
            label="Short alias"
            type="text"
            value={form.custom_alias}
            onChange={set("custom_alias")}
          />
          <Input
            label="Expires at"
            type="datetime-local"
            value={form.expires_at}
            onChange={set("expires_at")}
          />

          <label
            style={{
              display: "flex",
              alignItems: "center",
              gap: "8px",
              fontSize: "14px",
              cursor: "pointer",
            }}
          >
            <input
              type="checkbox"
              checked={form.is_active}
              onChange={set("is_active")}
              style={{ width: "auto" }}
            />
            Link active
          </label>

          <div style={{ display: "flex", gap: "10px", justifyContent: "flex-end", marginTop: "4px" }}>
            <Button type="button" variant="secondary" onClick={onClose}>
              Cancel
            </Button>
            <Button type="submit" loading={loading}>
              Save changes
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
