import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  Rectangle,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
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
  const short = n => new Intl.NumberFormat("en", { notation: "compact" }).format(n);

  const trend = data.trend.map(d => ({ ...d, revenue: Number(d.revenue) }));
  const regions = data.regions.map(d => ({ ...d, revenue: Number(d.revenue) }));
  const max = Math.max(...regions.map(d => d.revenue));

  const axis = { stroke: "#71717a", tick: { fill: "#e4e4e7" } };

  const tip = {
    formatter: v => show(v),
    contentStyle: {
      background: "#18181b",
      border: "1px solid #3f3f46",
      borderRadius: 10
    },
    labelStyle: { color: "#fff" },
  };

  return (
    <>
      <div className="stats">
        {[
          ["Revenue", data.kpis.revenue],
          ["Est. profit", data.kpis.est_profit],
          ["Units sold", data.kpis.units]
        ].map(([label, value]) => (
          <div className="panel" key={label}>
            <p>{label}</p>
            <strong>{show(value)}</strong>
          </div>
        ))}
      </div>

      <section className="panel">
        <h3>Monthly revenue</h3>
        <p>How sales have moved over time.</p>

        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={trend}>
            <CartesianGrid stroke="#27272a" vertical={false} />
            <XAxis dataKey="month" {...axis} />
            <YAxis tickFormatter={short} {...axis} />
            <Tooltip {...tip} />
            <Line
              dataKey="revenue"
              stroke="#2e9bff"
              strokeWidth={3}
            />
          </LineChart>
        </ResponsiveContainer>
      </section>

      <section className="panel">
        <h3>Revenue by region</h3>
        <p>The top region is highlighted in darker blue.</p>

        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={regions}>
            <CartesianGrid stroke="#27272a" vertical={false} />
            <XAxis dataKey="region" {...axis} />
            <YAxis tickFormatter={short} {...axis} />
            <Tooltip {...tip} cursor={{ fill: "#18181b" }} />
            <Bar
              dataKey="revenue"
              shape={props => (
                <Rectangle
                  {...props}
                  radius={[8, 8, 0, 0]}
                  fill={props.payload.revenue === max ? "#1d4ed8" : "#93c5fd"}
                />
              )}
            />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="panel">
        <h3>Low stock</h3>

        <table>
          <tbody>
            <tr>
              <th>Store</th>
              <th>Product</th>
              <th>Stock</th>
              <th>Days of cover</th>
            </tr>

            {data.low.map(r => (
              <tr key={r.store_id + r.product_id}>
                <td>{r.store_id}</td>
                <td>{r.product_id}</td>
                <td>{r.closing_stock}</td>
                <td>{r.days_of_cover}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );

  
}