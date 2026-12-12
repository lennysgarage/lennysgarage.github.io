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
                    I help build <a href="https://project-kessel.github.io/docs/start-here/understanding-kessel/">Kessel</a>,
                    an authorization service at Red Hat. We use SpiceDB to answer questions like
                    “Can this user edit this workspace?”
                </p>
                <p>
                    I helped <a href="https://github.com/project-kessel/insights-rbac/pull/1240">sync roles</a>{' '}
                    and <a href="https://github.com/project-kessel/relations-api/pull/501">prevent stale writes</a> during
                    Kafka rebalances. I also added <a href="https://github.com/project-kessel/relations-api/pull/352">consistency tokens</a> so
                    permission checks and <a href="https://github.com/project-kessel/docs/pull/111">workspace listings in five SDKs</a> can
                    reflect recent access changes.
                </p>
                <h3>Red Hat internship · 2022–23</h3>
                <p>
                    I worked on a Kubernetes controller that combined Argo CD application status across clusters
                    into <a href="https://github.com/open-cluster-management-io/multicloud-integrations/commit/e8f432319d40d4c626427287ec42a0ccf2228c07">one report</a>.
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
