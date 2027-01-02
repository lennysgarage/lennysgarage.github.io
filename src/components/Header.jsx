import { useEffect, useState } from 'react';
import { NavLink } from 'react-router-dom';
import { HashLink } from 'react-router-hash-link';
import { FiMoon, FiSun } from 'react-icons/fi';
import { ProjectsButton } from './Projects';

const systemDark = () => window.matchMedia?.('(prefers-color-scheme: dark)');

export default function Header() {
    const [system, setSystem] = useState(() => Boolean(systemDark()?.matches));
    // null until the visitor uses the switch, so the page keeps following their system.
    const [choice, setChoice] = useState(null);
    const night = choice ?? system;

    useEffect(() => {
        const query = systemDark();
        const update = event => setSystem(event.matches);
        query?.addEventListener('change', update);
        return () => query?.removeEventListener('change', update);
    }, []);

    useEffect(() => {
        document.documentElement.classList.toggle('after-hours', night);
        document.querySelector('meta[name="theme-color"]')?.setAttribute('content', night ? '#1e1e28' : '#fcf9f0');
    }, [night]);

    return (
        <header className="site-header wrap" id="top">
            <a href="#main" className="skip">Skip to content</a>
            <HashLink className="brand" to="/#top">lennysgarage</HashLink>
            <nav aria-label="Main">
                <ProjectsButton>Projects</ProjectsButton>
                <NavLink to="/blog">Notes</NavLink>
                <a className="out" href="/assets/Jonathan_Marcantonio_Resume.pdf" target="_blank" rel="noreferrer">Résumé</a>
                <button className="switch" aria-label="Night mode" aria-pressed={night} onClick={() => setChoice(!night)}>
                    <FiMoon className="moon" aria-hidden />
                    <FiSun className="sun" aria-hidden />
                </button>
            </nav>
        </header>
    );
}
