import { useEffect, useState } from "react";
import { Bar, BarChart, Line, LineChart, ResponsiveContainer,
         Tooltip, XAxis, YAxis } from "recharts";
import { api } from "./api";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all(["/kpis", "/trend", "/regions", "/low-stock"].map(p => api(p)))
      .then(([kpis, trend, regions, low]) => setData({ kpis, trend, regions, low }))
      .catch(e => setError(e.message));
  }, []);

  if (!data) return <p>{error || "Loading..."}</p>;
  const show = n => Math.round(Number(n)).toLocaleString();

  return (
    <>
      <h2>Revenue: {show(data.kpis.revenue)} | Est. profit: {show(data.kpis.est_profit)} | Units: {show(data.kpis.units)}</h2>
      <h3>Monthly revenue</h3>
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={data.trend}>
          <XAxis dataKey="month" /><YAxis width={90} /><Tooltip />
          <Line dataKey="revenue" />
        </LineChart>
      </ResponsiveContainer>
      <h3>Revenue by region</h3>
      <ResponsiveContainer width="100%" height={250}>
        <BarChart data={data.regions}>
          <XAxis dataKey="region" /><YAxis width={90} /><Tooltip />
          <Bar dataKey="revenue" fill="#4f46e5" />
        </BarChart>
      </ResponsiveContainer>
      <h3>Low stock</h3>
      <table><tbody>
        <tr><th>Store</th><th>Product</th><th>Stock</th><th>Days of cover</th></tr>
        {data.low.map(r => (
          <tr key={r.store_id + r.product_id}>
            <td>{r.store_id}</td><td>{r.product_id}</td>
            <td>{r.closing_stock}</td><td>{r.days_of_cover}</td>
          </tr>
        ))}
      </tbody></table>
    </>
  );
}