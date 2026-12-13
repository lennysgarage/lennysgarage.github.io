import { FaGithub, FaLinkedin } from 'react-icons/fa';
import { FiMail } from 'react-icons/fi';
import { contactEmail, social, filmProjects } from '../myData';
import Details from './Details';
import Garage from './Garage';
import { ProjectList } from './Projects';

function Work() {
    return (
        <Details className="work" trigger="Project Kessel" label="Red Hat · Software engineer" title="Project Kessel">
            <div className="essay">
                <p>
                    I help build <a href="https://github.com/project-kessel">Kessel</a>,
                    an authorization service at Red Hat. We use SpiceDB to answer questions like
                    “Can this user edit this workspace?”
                </p>
                <h3>Red Hat internship · 2022–23</h3>
                <p>
                    I worked on a Kubernetes controller that combined Argo CD application status across clusters
                    into one report. I changed it to process 500 resources at a time.
                </p>
            </div>
        </Details>
    );
}

export default function Home() {
    return (
        <div className="intro">
            <div className="bio">
                <h1>Jonathan<br />Marcantonio<span>.</span></h1>
                <div className="summary">
                    I’m a software engineer at <strong>Red Hat</strong> in Toronto, working on <Work />.
                    <div className="films">
                        I’ve built <Details trigger="four Letterboxd tools" label="Movie night" title="Letterboxd tools">
                            <ProjectList projects={filmProjects} />
                            <a className="out" href={social.letterboxd} target="_blank" rel="noreferrer">My Letterboxd profile</a>
                        </Details> and I still can’t pick a movie.
                    </div>
                </div>
                <div className="social">
                    <a className="icon" href={`mailto:${contactEmail}`}><FiMail aria-hidden />Email</a>
                    <a className="icon" href={social.github} target="_blank" rel="noreferrer"><FaGithub aria-hidden />GitHub</a>
                    <a className="icon" href={social.linkedin} target="_blank" rel="noreferrer"><FaLinkedin aria-hidden />LinkedIn</a>
                </div>
            </div>
            <Garage />
        </div>
    );
}
