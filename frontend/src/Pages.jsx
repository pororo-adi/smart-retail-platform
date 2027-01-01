
import { useEffect, useState } from "react";
import { api, json } from "./api";

export function Predict() {
  const [form, setForm] = useState({ store_id: "S001", product_id: "P0001", inventory_level: 100 });
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setError(""); setResult(null);
    try {
      setResult(await api("/predict", json("POST",
        { ...form, inventory_level: Number(form.inventory_level) })));
    } catch (err) { setError(err.message); }
  }

  return (
    <form className="card" onSubmit={submit}>
      {Object.keys(form).map(k => (
        <label key={k}>{k}
          <input required value={form[k]}
            onChange={e => setForm({ ...form, [k]: e.target.value })} />
        </label>
      ))}

      <button>Predict</button>
      <p>{error}</p>

      {result && (
        <div className="panel">
          <h3>Prediction Results</h3>
          <p>Prediction date: {result.date}</p>

          <section>
            <h3>Sales Forecasting</h3>
            <strong>{result.predicted_units} units</strong>
            <p>Predicted units sold for the next day.</p>
          </section>

          <section>
            <h3>Stockout Prediction</h3>
            <strong>{(result.stockout_risk_score * 100).toFixed(1)}%</strong>
            <p>Estimated stockout risk</p>
            <p>
              {result.stockout_alert
                ? "⚠️ Stockout alert"
                : "No alert"}
            </p>
          </section>
        </div>
      )}
    </form>
  );
}

export function Products({ isAdmin }) {
  const [rows, setRows] = useState([]);
  const [message, setMessage] = useState("");
  const load = () => api("/products").then(setRows).catch(e => setMessage(e.message));
  useEffect(() => { load(); }, []);

  async function run(path, options) {
    try { await api(path, options); setMessage("Done"); load(); }
    catch (err) { setMessage(err.message); }
  }

  function add() {
    const store_id = prompt("Store ID");
    const product_id = store_id && prompt("Product ID");
    const category = product_id && prompt("Category");
    if (category) run("/products", json("POST", { store_id, product_id, category }));
  }

  return (
    <>
      {isAdmin && <button onClick={add}>Add product</button>}
      <p>{message}</p>
      <table><tbody>
        {rows.map(r => {
          const path = `/products/${r.store_id}/${r.product_id}`;
          return (
            <tr key={path}>
              <td>{r.store_id}</td><td>{r.product_id}</td><td>{r.category}</td>
              {isAdmin && <td>
                <button onClick={() => {
                  const category = prompt("New category", r.category);
                  if (category) run(path, json("PUT", { category }));
                }}>Edit</button>
                <button onClick={() => confirm("Delete?") && run(path, { method: "DELETE" })}>Delete</button>
              </td>}
            </tr>
          );
        })}
      </tbody></table>
    </>
  );
}

export function Upload() {
  const [message, setMessage] = useState("");

  async function upload(e) {
    const file = e.target.files[0];
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    setMessage("Uploading...");
    try { setMessage(JSON.stringify(await api("/upload", { method: "POST", body }))); }
    catch (err) { setMessage(err.message); }
    e.target.value = "";
  }

  return (
    <div className="card">
      <input type="file" accept=".csv,.xlsx" onChange={upload} />
      <p>{message}</p>
    </div>
  );
}
