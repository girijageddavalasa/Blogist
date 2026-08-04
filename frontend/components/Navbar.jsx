import { LogOut, PenLine, Sparkles } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useState } from "react";

const Navbar = () => {
  const { user, logout } = useAuth();
  const [menu, setMenu] = useState(false);
  return <header className="site-nav">
    <Link className="brand" to="/" aria-label="Blogist home"><span className="brand-mark"><Sparkles size={19} /></span><span>Blogist<span className="brand-dot">.</span></span></Link>
    <nav className="nav-actions">
      {user && <Link className="nav-write" to="/create"><PenLine size={17} /><span>Write</span></Link>}
      {user ? <div className="profile-wrap">
        <button className="profile-button" onClick={() => setMenu(!menu)} aria-expanded={menu}><span className="mini-avatar">{user.username.slice(0, 1).toUpperCase()}</span><span className="profile-name">{user.username}</span></button>
        {menu && <button className="profile-menu" onClick={() => { logout(); setMenu(false); }}><LogOut size={16} /> Sign out</button>}
      </div> : <Link className="nav-login" to="/login">Log in</Link>}
    </nav>
  </header>;
};
export default Navbar;
