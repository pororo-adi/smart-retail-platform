import { useEffect, useState } from "react";
import { api, json } from "./api";
import Dashboard from "./Dashboard";
import { Predict, Products, Upload } from "./Pages";
import Insights from "./Insights";

function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  async function login(e) {
    e.preventDefault();
    try {
      const data = await api("/login", {
        method: "POST",
        body: new URLSearchParams({ username: email, password }),
      });
      sessionStorage.setItem("token", data.access_token);
      onLogin();
    } catch (err) { setMessage(err.message); }
  }

  async function register() {
    try {
      await api("/register", json("POST", { email, password }));
      setMessage("Account created. Now log in.");
    } catch (err) { setMessage(err.message); }
  }

  return (
    <form className="card" onSubmit={login}>
      <h1>Smart Retail</h1>
      <input type="email" placeholder="Email" required
        value={email} onChange={e => setEmail(e.target.value)} />
      <input type="password" placeholder="Password (8+ characters)" required
        value={password} onChange={e => setPassword(e.target.value)} />
      <button>Log in</button>
      <button type="button" onClick={register}>Register</button>
      <p>{message}</p>
    </form>
  );
}

export default function App() {
  const [logged, setLogged] = useState(!!sessionStorage.getItem("token"));
  const [user, setUser] = useState(null);
  const [page, setPage] = useState("Dashboard");

  useEffect(() => {
    if (logged) api("/me").then(setUser).catch(() => {});
  }, [logged]);

  if (!logged) return <Login onLogin={() => setLogged(true)} />;
  if (!user) return <p>Loading...</p>;

  const isAdmin = user.role === "admin";
  const pages = ["Dashboard", "Insights", "Predict", "Products", ...(isAdmin ? ["Upload"] : [])];
  //{page === "Insights" && <Insights />}

  return (
    <main>
      <nav>
  {pages.map(p => (
    <button key={p} className={page === p ? "active" : ""} onClick={() => setPage(p)}>
      {p}
    </button>
  ))}
  <button className="logout"
    onClick={() => { sessionStorage.clear(); window.location.reload(); }}>
    Log out
  </button>
</nav>
      {page === "Dashboard" && <Dashboard />}
      {page === "Insights" && <Insights />}
      {page === "Predict" && <Predict />}
      {page === "Products" && <Products isAdmin={isAdmin} />}
      {page === "Upload" && <Upload />}
    </main>
  );
}