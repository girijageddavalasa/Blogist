import { ArrowRight, Eye, EyeOff, Sparkles } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { toast } from "react-toastify";

const Register = () => {
  const { login, user } = useAuth();
  const [formdata, setFormData] = useState({ username: "", email: "", password: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  if (user) return <Navigate to="/" replace />;

  const handleRegister = async (event) => {
    event.preventDefault(); setLoading(true);
    try {
      const res = await fetch("/api/v1/auth/register", { method: "POST", credentials: "include", body: JSON.stringify(formdata), headers: { "Content-Type": "application/json" } });
      const data = await res.json();
      if (!res.ok) { toast.error(typeof data.message === "string" ? data.message : "Please check your details"); return; }
      login(data); toast.success("Welcome to Blogist!"); navigate("/");
    } catch { toast.error("Could not reach Blogist. Is the API running?"); }
    finally { setLoading(false); }
  };

  return <main className="auth-page">
    <section className="auth-visual register-visual"><div className="auth-stars"></div><div className="auth-orb"><span>✍️</span></div><div className="auth-quote"><Sparkles size={18} /><p>Every great story starts with one brave sentence.</p><small>Your blank page is waiting.</small></div></section>
    <section className="auth-panel"><div className="auth-form-wrap">
      <span className="eyebrow">Join the community</span><h1>Make a home<br />for your ideas.</h1><p className="auth-intro">Create your free account and start publishing in minutes.</p>
      <form onSubmit={handleRegister} className="auth-form">
        <label>Username<input type="text" minLength="5" required placeholder="Your writing name" value={formdata.username} onChange={(e) => setFormData({ ...formdata, username: e.target.value })} /></label>
        <label>Email address<input type="email" required placeholder="you@example.com" value={formdata.email} onChange={(e) => setFormData({ ...formdata, email: e.target.value })} /></label>
        <label>Password<div className="password-field"><input type={showPassword ? "text" : "password"} minLength="5" required placeholder="At least 5 characters" value={formdata.password} onChange={(e) => setFormData({ ...formdata, password: e.target.value })} /><button type="button" onClick={() => setShowPassword(!showPassword)}>{showPassword ? <EyeOff size={18} /> : <Eye size={18} />}</button></div></label>
        <button className="auth-submit" disabled={loading}>{loading ? "Creating your space…" : <>Create account <ArrowRight size={18} /></>}</button>
      </form>
      <p className="auth-switch">Already have an account? <Link to="/login">Log in</Link></p>
    </div></section>
  </main>;
};
export default Register;
