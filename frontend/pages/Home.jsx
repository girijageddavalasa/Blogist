import { ArrowRight, PenLine } from "lucide-react";
import { Link } from "react-router-dom";
import Blogs from "../components/Blogs";
import { useAuth } from "../context/AuthContext";

const Home = () => {
  const { user } = useAuth();
  return <main className="home-shell">
    <section className="hero">
      <div className="hero-copy">
        <span className="eyebrow"><span>✦</span> Stories worth staying for</span>
        <h1>Ideas look better<br />when they’re <em>alive.</em></h1>
        <p>Blogist is a quiet corner for loud thoughts. Write beautifully, publish instantly, and find people worth reading.</p>
        <div className="hero-actions">
          <Link className="button-primary" to={user ? "/create" : "/register"}>{user ? <><PenLine size={18} /> Start writing</> : <>Join Blogist <ArrowRight size={18} /></>}</Link>
          <a className="button-ghost" href="#stories">Explore stories</a>
        </div>
      </div>
      <div className="hero-art" aria-hidden="true">
        <div className="orbit orbit-one"></div><div className="orbit orbit-two"></div>
        <div className="hero-card hero-card-one"><span>💭</span><small>think it</small></div>
        <div className="hero-card hero-card-two"><span>✍️</span><small>write it</small></div>
        <div className="hero-card hero-card-three"><span>✨</span><small>share it</small></div>
        <div className="hero-sun">B<span>.</span></div>
      </div>
    </section>
    <Blogs />
  </main>;
};
export default Home;
