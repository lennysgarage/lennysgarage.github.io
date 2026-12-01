import React from "react";
import "./Projects.css";

const Projects = ({ featured, projects }) => (
    <section className="workContainer" id="projects" aria-labelledby="projects-heading">
        <h2 className="section-heading" id="projects-heading">Projects.</h2>
        <div className="featured-projects">
            {featured.map(project => (
                <article key={project.title}>
                    <a className="project-preview" href={project.url} target="_blank" rel="noreferrer"
                        aria-label={project.video ? `Watch the ${project.title} demo` : `Open ${project.title}`}>
                        <img src={project.imageSrc} alt={project.imageAlt} loading="lazy" />
                        {project.video && <span className="demo-play" aria-hidden="true">▶</span>}
                    </a>
                    <div className="project-description">
                        <h3>{project.title}</h3>
                        <p>{project.short}</p>
                        <div className="project-links">
                            <a href={project.url} target="_blank" rel="noreferrer">
                                {project.video ? "Watch demo" : "Explore the map"}
                            </a>
                            <a href={project.git} target="_blank" rel="noreferrer" aria-label={`${project.title} on GitHub`}>GitHub</a>
                        </div>
                    </div>
                </article>
            ))}
        </div>
        <details className="project-archive">
            <summary>More projects ({projects.length})</summary>
            <ul>
                {projects.map(project => (
                    <li key={project.id}>
                        <a href={project.url} target="_blank" rel="noreferrer">{project.title}</a>
                        <p>{project.short}</p>
                        <a href={project.git} target="_blank" rel="noreferrer" aria-label={`${project.title} on GitHub`}>GitHub</a>
                    </li>
                ))}
            </ul>
        </details>
    </section>
);

export default Projects;
