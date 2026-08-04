const palettes = [["#281454", "#7c3aed", "#f8d65c"], ["#071d3d", "#126b8d", "#f6c453"], ["#3b123f", "#bd3f7a", "#ffd166"], ["#15352e", "#27896f", "#f7d154"], ["#351620", "#b44b44", "#ffd369"]];
const emojis = ["💡", "🌙", "🚀", "🎨", "🌿", "🪐", "🧠", "🎧", "☕", "📚"];
const hashText = (text = "") => [...text].reduce((sum, char) => sum + char.charCodeAt(0), 0);

const BlogThumbnail = ({ title, large = false }) => {
  const hash = hashText(title);
  const palette = palettes[hash % palettes.length];
  return <div className={`blog-thumbnail ${large ? "thumbnail-large" : ""}`} style={{ background: `linear-gradient(135deg, ${palette[0]}, ${palette[1]})` }} aria-hidden="true">
    <span className="thumb-orb" style={{ background: palette[2] }}></span><span className="thumb-grid"></span>
    <span className="thumb-emoji">{emojis[hash % emojis.length]}</span><span className="thumb-letter">{title?.slice(0, 1).toUpperCase()}</span>
  </div>;
};
export default BlogThumbnail;
