import React, { useEffect } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import './Notes.css';

export function noteUrl(post) {
    const [year, month, day] = post.date.split('-');
    return `/blog/${year}/${month.padStart(2, '0')}/${day.padStart(2, '0')}/${post.slug}`;
}

export function NoteMeta({ post }) {
    const [year, month, day] = post.date.split('-').map(Number);
    const date = new Date(year, month - 1, day).toLocaleDateString('en-US', {
        month: 'long', day: 'numeric', year: 'numeric',
    });
    return (
        <p className="notes-meta">
            <time dateTime={post.date}>{date}</time>
            {post.topic && ` · ${post.topic}`}
        </p>
    );
}

export default function NotesLayout() {
    const { pathname } = useLocation();
    useEffect(() => {
        window.scrollTo({ top: 0, behavior: 'instant' });
    }, [pathname]);

    return <main id="main" className="notes-content wrap"><Outlet /></main>;
}
