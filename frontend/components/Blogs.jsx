import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { ArrowUpRight, ChevronLeft, ChevronRight } from "lucide-react";
import BlogThumbnail from "./BlogThumbnail";

const PAGE_SIZE = 6;
const Blogs = () => {
  const [blogs, setBlogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [totalPages, setTotalPages] = useState(1);
  const [searchParams, setSearchParams] = useSearchParams();
  const page = Math.max(Number(searchParams.get("page")) || 1, 1);

  useEffect(() => {
    const fetchBlogs = async () => {
      setLoading(true);
      try {
        const res = await fetch(`/api/v1/blog?page=${page}&limit=${PAGE_SIZE}`);
        if (!res.ok) throw new Error("Unable to fetch stories");
        const data = await res.json();
        setBlogs(data.blogs || []); setTotalPages(Math.max(data.totalPages || 1, 1));
      } catch (err) { console.error(err); setBlogs([]); }
      finally { setLoading(false); }
    };
    fetchBlogs();
  }, [page]);

  const changePage = (nextPage) => { setSearchParams(nextPage > 1 ? { page: nextPage } : {}); document.querySelector("#stories")?.scrollIntoView({ behavior: "smooth" }); };
  return <section className="stories" id="stories">
    <div className="section-heading"><div><span className="eyebrow">Fresh from the community</span><h2>Today’s good reads</h2></div><span className="story-count">Page {page} of {totalPages}</span></div>
    {loading ? <div className="story-grid">{Array.from({ length: 6 }, (_, i) => <div className="story-skeleton" key={i} />)}</div>
      : blogs.length ? <div className="story-grid">{blogs.map((blog) => <article className="story-card" key={blog._id}><Link to={`/blog/${blog.slug}`} className="story-link">
        <BlogThumbnail title={blog.title} /><div className="story-body">
          <div className="story-meta"><span>STORY</span><time>{new Date(blog.createdAt).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" })}</time></div>
          <h3>{blog.title}</h3><p>{blog.description}</p>
          <div className="story-author"><span className="mini-avatar">{blog.author?.username?.slice(0, 1).toUpperCase()}</span><span><strong>{blog.author?.username}</strong><small>Author</small></span><ArrowUpRight className="story-arrow" size={20} /></div>
        </div></Link></article>)}</div>
      : <div className="empty-stories"><span>🪄</span><h3>The first page is still blank.</h3><p>Be the one who starts the conversation.</p><Link to="/create">Write the first story</Link></div>}
    {totalPages > 1 && <div className="pagination"><button onClick={() => changePage(page - 1)} disabled={page <= 1}><ChevronLeft size={18} /> Previous</button><span>{page} / {totalPages}</span><button onClick={() => changePage(page + 1)} disabled={page >= totalPages}>Next <ChevronRight size={18} /></button></div>}
  </section>;
};
export default Blogs;
