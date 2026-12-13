import { allProjects, featuredProjects, social } from '../myData';
import Details from './Details';
import './Projects.css';

export function ProjectLink({ project, className }) {
    const { title, url, repo, video } = project;
    return (
        <a className={className} href={url || `${social.github}/${repo}`} target="_blank" rel="noreferrer"
            aria-label={video ? `Watch the ${title} video` : title}>
            <span>{title}</span>
        </a>
    );
}

export function ProjectList({ projects }) {
    return (
        <ul>
            {projects.map(project => (
                <li key={project.repo}>
                    <ProjectLink project={project} className="out" />
                    <p>{project.short}</p>
                    {project.url && (
                        <a className="out" href={`${social.github}/${project.repo}`} target="_blank" rel="noreferrer"
                            aria-label={`Code for ${project.title} on GitHub`}>Code</a>
                    )}
                </li>
            ))}
        </ul>
    );
}

export function ProjectsButton({ children, className }) {
    return (
        <Details trigger={children} className={className} label="Project index" title="All projects">
            <ProjectList projects={allProjects} />
        </Details>
    );
}

export default function Projects() {
    return (
        <section id="projects" aria-labelledby="project-title">
            <div className="heading">
                <h2 id="project-title">Side projects</h2>
                <ProjectsButton className="next">All {allProjects.length} projects</ProjectsButton>
            </div>
            <div className="picks">
                {featuredProjects.map(project => (
                    <article key={project.repo}>
                        <img src={`/art/${project.icon}.png`} alt="" width="72" height="72" />
                        <div>
                            <h3><ProjectLink project={project} className="out" /></h3>
                            <p>{project.short}</p>
                        </div>
                    </article>
                ))}
            </div>
        </section>
    );
}
