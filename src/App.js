import './App.css';
import { Routes, Route } from "react-router-dom";
import Landing from './components/Landing'
import Blog from './components/Blog'
import BlogPost from './components/BlogPost'
import NotesLayout from './components/NotesLayout'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/blog" element={<NotesLayout />}>
        <Route index element={<Blog />} />
        <Route path=":year/:month/:day/:slug" element={<BlogPost />} />
        <Route path=":slug" element={<BlogPost />} />
      </Route>
    </Routes>
  );
}

export default App;
