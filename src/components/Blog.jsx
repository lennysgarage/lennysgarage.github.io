import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { noteUrl, NoteMeta } from './NotesLayout';

const Blog = ({ initialPosts }) => {
    const [posts, setPosts] = useState(initialPosts ?? []);
    const [loading, setLoading] = useState(!initialPosts);
    const [error, setError] = useState(null);

    useEffect(() => {
        // Have the note reader ready before someone opens one.
        import('./BlogPost');
        if (initialPosts) return;

        const loadPosts = async () => {
            try {
                const publicUrl = process.env.PUBLIC_URL || '';
                const res = await fetch(`${publicUrl}/blog/blog-manifest.json`);
                if (!res.ok) {
                    throw new Error(`Failed to fetch manifest: ${res.status} ${res.statusText}`);
                }
                const manifest = await res.json();
                // Manifest is already sorted newest-first by the build script,
                // but guard against manual edits.
                manifest.sort((a, b) => new Date(b.date) - new Date(a.date));
                setPosts(manifest);
                setLoading(false);
            } catch (err) {
                console.error('Error loading blog posts:', err);
                setError(err.message);
                setLoading(false);
            }
        };

        loadPosts();
    }, [initialPosts]);

    return (
        <>
            <header className="notes-index-heading">
                <h1>Notes.</h1>
                <a href={`${process.env.PUBLIC_URL || ''}/blog/index.xml`} aria-label="Notes RSS feed">RSS</a>
            </header>
            {loading && <p role="status">Loading notes…</p>}
            {error && <p role="alert">Couldn’t load notes. Please try again.</p>}
            {!loading && !error && posts.length === 0 && <p>No notes yet.</p>}
            {posts.map(post => (
                <article key={post.slug} className="notes-entry">
                    <NoteMeta post={post} />
                    <div>
                        <h2><Link to={noteUrl(post)}>{post.title}</Link></h2>
                        {post.excerpt && <p>{post.excerpt}</p>}
                    </div>
                </article>
            ))}
        </>
    );
};

export default Blog;
