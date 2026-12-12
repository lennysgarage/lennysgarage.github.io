import { useEffect, useState } from 'react';
import { NavLink } from 'react-router-dom';
import { HashLink } from 'react-router-hash-link';
import { FiMoon, FiSun } from 'react-icons/fi';

export default function Header() {
    const [night, setNight] = useState(false);

    useEffect(() => {
        document.documentElement.classList.toggle('after-hours', night);
        document.querySelector('meta[name="theme-color"]')?.setAttribute('content', night ? '#1e1e28' : '#fcf9f0');
    }, [night]);

    return (
        <header className="site-header wrap" id="top">
            <a href="#main" className="skip">Skip to content</a>
            <HashLink className="brand" to="/#top">
                <img src="/art/avatar.png" width="42" height="42" alt="" /> lennysgarage
            </HashLink>
            <nav aria-label="Main">
                <HashLink to="/#projects">Projects</HashLink>
                <NavLink to="/blog">Notes</NavLink>
                <a className="out" href="/assets/Jonathan_Marcantonio_Resume.pdf" target="_blank" rel="noreferrer">Résumé</a>
                <button className="switch" aria-label="Night mode" aria-pressed={night} onClick={() => setNight(!night)}>
                    {night ? <FiSun aria-hidden /> : <FiMoon aria-hidden />}
                </button>
            </nav>
        </header>
    );
}
