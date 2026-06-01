const styles = {
  btnBase: {
    display: "inline-flex",
    alignItems: "center",
    gap: "6px",
    fontWeight: 500,
    fontSize: "14px",
    borderRadius: "8px",
    padding: "8px 16px",
    transition: "all 0.15s",
    border: "none",
    cursor: "pointer",
  },
};

export function Button({ children, variant = "primary", size = "md", loading, ...props }) {
  const variants = {
    primary: { background: "var(--color-primary)", color: "#fff" },
    secondary: {
      background: "transparent",
      color: "var(--color-text)",
      border: "1px solid var(--color-border)",
    },
    danger: { background: "var(--color-danger)", color: "#fff" },
    ghost: { background: "transparent", color: "var(--color-text-muted)" },
  };
  const sizes = {
    sm: { padding: "5px 10px", fontSize: "13px" },
    md: { padding: "8px 16px", fontSize: "14px" },
    lg: { padding: "11px 22px", fontSize: "15px" },
  };

  return (
    <button
      style={{ ...styles.btnBase, ...variants[variant], ...sizes[size] }}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading ? "Loading…" : children}
    </button>
  );
}

export function Input({ label, error, ...props }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
      {label && (
        <label style={{ fontSize: "13px", fontWeight: 500, color: "var(--color-text)" }}>
          {label}
        </label>
      )}
      <input {...props} />
      {error && <span style={{ fontSize: "12px", color: "var(--color-danger)" }}>{error}</span>}
    </div>
  );
}

export function Card({ children, style, ...props }) {
  return (
    <div
      style={{
        background: "var(--color-surface)",
        border: "1px solid var(--color-border)",
        borderRadius: "12px",
        padding: "20px",
        boxShadow: "var(--shadow-sm)",
        ...style,
      }}
      {...props}
    >
      {children}
    </div>
  );
}

export function Badge({ children, color = "default" }) {
  const colors = {
    default: { background: "var(--color-border)", color: "var(--color-text-muted)" },
    green: { background: "#dcfce7", color: "#15803d" },
    red: { background: "#fee2e2", color: "#b91c1c" },
    blue: { background: "#dbeafe", color: "#1d4ed8" },
    yellow: { background: "#fef9c3", color: "#a16207" },
  };
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: "4px",
        fontSize: "11px",
        fontWeight: 600,
        ...colors[color],
      }}
    >
      {children}
    </span>
  );
}

export function Alert({ children, type = "error" }) {
  const types = {
    error: { background: "#fee2e2", color: "#b91c1c", border: "1px solid #fca5a5" },
    success: { background: "#dcfce7", color: "#15803d", border: "1px solid #86efac" },
  };
  return (
    <div
      style={{
        padding: "10px 14px",
        borderRadius: "8px",
        fontSize: "14px",
        ...types[type],
      }}
    >
      {children}
    </div>
  );
}

export function Spinner() {
  return (
    <div style={{ textAlign: "center", padding: "40px", color: "var(--color-text-muted)" }}>
      Loading…
    </div>
  );
}
