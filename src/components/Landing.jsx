import Home from './Home';
import Projects from './Projects';
import { contactEmail, social } from '../myData';

export default function Landing() {
    return (
        <>
            <main id="main" className="wrap">
                <Home />
                <Projects />
            </main>
            <footer id="contact" className="site-footer wrap">
                <p>Jonathan Marcantonio</p>
                <a href={`mailto:${contactEmail}`}>Email</a>
                <a className="out" href={social.letterboxd} target="_blank" rel="noreferrer">Letterboxd</a>
                <a href="#top">Back to top ↑</a>
            </footer>
        </>
    );
}
