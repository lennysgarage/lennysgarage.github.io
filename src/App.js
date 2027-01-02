import { lazy, Suspense } from 'react';
import './App.css';
import { Routes, Route } from "react-router-dom";
import Header from './components/Header'
import Landing from './components/Landing'
import Blog from './components/Blog'
import NotesLayout from './components/NotesLayout'

// The Markdown renderer is half the site's JavaScript, and only notes need it.
const BlogPost = lazy(() => import('./components/BlogPost'));

function App({ posts, post }) {
  const note = <Suspense fallback={<p role="status">Loading note…</p>}><BlogPost initialPost={post} /></Suspense>;

  return (
    <>
      <Header />
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/blog" element={<NotesLayout />}>
          <Route index element={<Blog initialPosts={posts} />} />
          <Route path=":year/:month/:day/:slug" element={note} />
          <Route path=":slug" element={note} />
        </Route>
      </Routes>
    </>
  );
}

export default App;
