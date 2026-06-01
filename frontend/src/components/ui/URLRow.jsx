import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Badge, Button } from "../ui";

const BASE_URL = import.meta.env.VITE_API_URL || window.location.origin.replace("5173", "8000");

export default function URLRow({ url, onEdit, onDelete }) {
  const navigate = useNavigate();
  const [copied, setCopied] = useState(false);

  const shortUrl = `${BASE_URL}/${url.short_code}`;

  const copy = async () => {
    await navigator.clipboard.writeText(shortUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const truncate = (str, n) => (str.length > n ? str.slice(0, n) + "…" : str);

  return (
    <tr
      style={{
        borderBottom: "1px solid var(--color-border)",
        transition: "background 0.1s",
      }}
    >
      <td style={{ padding: "12px 16px" }}>
        <div style={{ fontWeight: 500, fontSize: "14px", fontFamily: "monospace" }}>
          /{url.short_code}
        </div>
        <div
          style={{
            fontSize: "12px",
            color: "var(--color-text-muted)",
            marginTop: "2px",
          }}
          title={url.original_url}
        >
          {truncate(url.original_url, 60)}
        </div>
      </td>

      <td style={{ padding: "12px 16px", textAlign: "center" }}>
        <Badge color={url.is_active && !url.is_expired ? "green" : "red"}>
          {url.is_expired ? "expired" : url.is_active ? "active" : "disabled"}
        </Badge>
      </td>

      <td style={{ padding: "12px 16px", textAlign: "right", fontSize: "14px", fontWeight: 600 }}>
        {url.click_count ?? 0}
      </td>

      <td style={{ padding: "12px 16px" }}>
        <div style={{ display: "flex", gap: "6px", justifyContent: "flex-end" }}>
          <Button
            variant="ghost"
            size="sm"
            onClick={copy}
            title="Copy short URL"
          >
            {copied ? "✓" : "Copy"}
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => navigate(`/analytics/${url.id}`)}
          >
            Analytics
          </Button>
          <Button variant="ghost" size="sm" onClick={() => onEdit(url)}>
            Edit
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              if (confirm("Delete this link?")) onDelete(url.id);
            }}
            style={{ color: "var(--color-danger)" }}
          >
            Delete
          </Button>
        </div>
      </td>
    </tr>
  );
}
