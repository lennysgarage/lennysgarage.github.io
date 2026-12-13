import { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import './Details.css';

export default function Details({ trigger, label, title, className, children }) {
    const dialog = useRef(null);
    const [open, setOpen] = useState(false);

    useEffect(() => {
        if (open) dialog.current.showModal();
    }, [open]);

    return (
        <>
            <button className={className} aria-haspopup="dialog" onClick={() => setOpen(true)}>{trigger}</button>
            {open && createPortal(
                <dialog ref={dialog} className="reader" aria-label={title} onClose={() => setOpen(false)}
                    onClick={event => {
                        if (event.target === event.currentTarget) dialog.current.close();
                    }}>
                    <div className="bar">
                        <b>{label}</b>
                        <button aria-label="Close" onClick={() => dialog.current.close()}>×</button>
                    </div>
                    <article>
                        <h2>{title}</h2>
                        {children}
                    </article>
                </dialog>, document.body)}
        </>
    );
}
