import { useEffect, useRef, useState } from 'react';
import { featuredProjects } from '../myData';
import { ProjectLink } from './Projects';
import './Garage.css';

function Heart() {
    return (
        <svg aria-hidden="true" viewBox="0 0 15 13" shapeRendering="crispEdges">
            <path fill="#242035" d="M1 2h1V1h4v1h1v1h1V2h1V1h4v1h1v1h1v4h-1v1h-1v1h-1v1h-1v1h-1v1H9v1H6v-1H5v-1H4v-1H3V9H2V8H1V7H0V3h1Z"/>
            <path fill="#f45538" d="M2 3h1V2h3v1h1v1h1V3h1V2h3v1h1v1h1v2h-1v1h-1v1h-1v1h-1v1H9v1H8v1H7v-1H6v-1H5V9H4V8H3V7H2V6H1V4h1Z"/>
            <path fill="#ffe6c5" d="M3 3h2v1H4v1H3Z"/>
        </svg>
    );
}

function Cat() {
    const [purring, setPurring] = useState(false);
    const timer = useRef();
    useEffect(() => () => clearTimeout(timer.current), []);

    function pet() {
        clearTimeout(timer.current);
        setPurring(true);
        timer.current = setTimeout(() => setPurring(false), 1100);
    }

    return (
        <button className={purring ? 'cat purr' : 'cat'} aria-label="Pet the cat" onClick={pet}>
            <Heart />
        </button>
    );
}

export default function Garage() {
    return (
        <div className="portrait-scene">
            <div className="portrait">
                <div className="crop">
                    <img src="/assets/landingPageImage.jpg" width="1158" height="1158" alt="Jonathan in a yellow cap." />
                </div>
                <Heart />
            </div>
            <div className="scene">
                <img className="day" src="/art/garage.png" width="300" height="219"
                    alt="A pixel art garage with a map on the monitor, a desk display, and a compass on the wall. A ginger cat naps in the driveway." />
                <img className="night" src="/art/garage-night.png" width="300" height="219" alt="" />
                {featuredProjects.map(project => (
                    <ProjectLink key={project.repo} project={project} className={`hotspot ${project.hotspot}`} />
                ))}
                <Cat />
            </div>
        </div>
    );
}
