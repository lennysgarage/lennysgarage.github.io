import { useRef } from 'react';
import { createPortal } from 'react-dom';
import './Details.css';

export default function Details({ trigger, label, title, className, children }) {
    const dialog = useRef(null);

    function open() {
        dialog.current.showModal();
        dialog.current.scrollTop = 0;
    }

    return (
        <>
            <button className={className} aria-haspopup="dialog" onClick={open}>{trigger}</button>
            {createPortal(
                <dialog ref={dialog} className="reader" aria-label={title}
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
