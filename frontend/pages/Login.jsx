import { ArrowRight, Eye, EyeOff, Sparkles } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { toast } from "react-toastify";

const Login = () => {
  const { login, user } = useAuth();
  const [formdata, setFormData] = useState({ email: "", password: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  if (user) return <Navigate to="/" replace />;

  const handleLogin = async (event) => {
    event.preventDefault(); setLoading(true);
    try {
      const res = await fetch("/api/v1/auth/login", { method: "POST", credentials: "include", body: JSON.stringify(formdata), headers: { "Content-Type": "application/json" } });
      const data = await res.json();
      if (!res.ok) { toast.error(data.message || "Could not log in"); return; }
      login(data); navigate("/");
    } catch { toast.error("Could not reach Blogist. Is the API running?"); }
    finally { setLoading(false); }
  };

  return <main className="auth-page">
    <section className="auth-visual">
      <div className="auth-stars"></div><div className="auth-orb"><span>👁️</span></div>
      <div className="auth-quote"><Sparkles size={18} /><p>“There is no greater agony than bearing an untold story inside you.”</p><small>— Maya Angelou</small></div>
    </section>
    <section className="auth-panel"><div className="auth-form-wrap">
      <span className="eyebrow">Welcome back</span><h1>Keep your story<br />moving forward.</h1><p className="auth-intro">Log in to write, edit, and publish your next idea.</p>
      <form onSubmit={handleLogin} className="auth-form">
        <label>Email address<input type="email" required placeholder="you@example.com" value={formdata.email} onChange={(e) => setFormData({ ...formdata, email: e.target.value })} /></label>
        <label>Password<div className="password-field"><input type={showPassword ? "text" : "password"} required placeholder="Your password" value={formdata.password} onChange={(e) => setFormData({ ...formdata, password: e.target.value })} /><button type="button" onClick={() => setShowPassword(!showPassword)} aria-label="Show password">{showPassword ? <EyeOff size={18} /> : <Eye size={18} />}</button></div></label>
        <button className="auth-submit" disabled={loading}>{loading ? "Opening Blogist…" : <>Log in <ArrowRight size={18} /></>}</button>
      </form>
      <p className="auth-switch">New to Blogist? <Link to="/register">Create an account</Link></p>
    </div></section>
  </main>;
};
export default Login;
