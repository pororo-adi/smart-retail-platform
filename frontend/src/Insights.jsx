import { useEffect, useState } from "react";
import { api } from "./api";

export default function Insights() {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/insights").then(setRows).catch(e => setError(e.message));
  }, []);

  async function download() {
    const res = await fetch("http://127.0.0.1:8000/api/report", {
      headers: { Authorization: `Bearer ${sessionStorage.getItem("token")}` },
    });
    if (!res.ok) return setError("Download failed. Try logging in again.");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(await res.blob());
    link.download = "report.csv";
    link.click();
    URL.revokeObjectURL(link.href);
  }

  if (!rows) return <p>{error || "Loading..."}</p>;

  return (
    <>
      <button onClick={download}>Download report</button>
      <p>{error || `${rows.length} insights`}</p>
      <table><tbody>
        {rows.map((r, i) => (
          <tr key={i}>
            <td>{r.type}</td><td>{r.store_id}</td><td>{r.product_id}</td>
            <td>{r.message}</td><td>{r.recommendation}</td>
          </tr>
        ))}
      </tbody></table>
    </>
  );
}