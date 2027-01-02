import React, { useState, useEffect } from 'react';
import { useParams, Link, Navigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { noteUrl, NoteMeta } from './NotesLayout';

const BlogPost = ({ initialPost }) => {
    const { year, month, day, slug } = useParams();
    const prerendered = initialPost?.slug === slug ? initialPost : null;
    const [post, setPost] = useState(prerendered);
    const [loading, setLoading] = useState(!prerendered);
    const [error, setError] = useState(null);
    const [redirect, setRedirect] = useState(null);

    useEffect(() => {
        let cancelled = false;
        const loadPost = async () => {
            setError(null);
            setRedirect(null);
            if (prerendered && year) {
                setPost(prerendered);
                setLoading(false);
                return;
            }
            setLoading(true);
            try {
                const publicUrl = process.env.PUBLIC_URL || '';
                const res = await fetch(`${publicUrl}/blog/blog-manifest.json`);
                if (!res.ok) {
                    throw new Error(`Failed to fetch manifest: ${res.status} ${res.statusText}`);
                }
                const manifest = await res.json();
                const postInfo = manifest.find((p) => p.slug === slug);

                if (!postInfo) {
                    if (!cancelled) setError('Post not found');
                    if (!cancelled) setLoading(false);
                    return;
                }

                // Canonicalize: flat /blog/:slug -> dated URL.
                if (!year) {
                    if (!cancelled) setRedirect(noteUrl(postInfo));
                    return;
                }

                const mdRes = await fetch(`${publicUrl}/blog/${postInfo.filename}`);
                if (!mdRes.ok) {
                    throw new Error(`Failed to fetch ${postInfo.filename}: ${mdRes.status} ${mdRes.statusText}`);
                }
                const post = await mdRes.json();

                if (!cancelled) {
                    setPost(post);
                    setLoading(false);
                }
            } catch (err) {
                console.error('Error loading blog post:', err);
                if (!cancelled) {
                    setError('Failed to load blog post');
                    setLoading(false);
                }
            }
        };

        loadPost();
        return () => { cancelled = true; };
    }, [slug, year, month, day, prerendered]);

    if (!year && redirect) {
        return <Navigate to={redirect} replace />;
    }

    if (loading) return <p role="status">Loading note…</p>;

    if (error || !post) {
        return <p role="alert">{error || 'Post not found'}. <Link to="/blog">All notes</Link></p>;
    }

    return (
        <article className="notes-article">
            <header className="notes-intro">
                <h1>{post.title}</h1>
                <NoteMeta post={post} />
            </header>
            <div className="notes-prose">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{post.content}</ReactMarkdown>
            </div>
            <footer><Link to="/blog">← All notes</Link></footer>
        </article>
    );
};

export default BlogPost;
