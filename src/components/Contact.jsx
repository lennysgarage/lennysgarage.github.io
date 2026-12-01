import React from "react";
import { FaEnvelope, FaLinkedin, FaGithub } from "react-icons/fa";
import { SiLetterboxd } from "react-icons/si";

const Contact = ({ contactEmail, contactPara, socialLinks }) => (
    <section className="contactContainer" id="contact" aria-labelledby="contact-heading">
        <h2 className="section-heading" id="contact-heading">Get in touch.</h2>
        <p>{contactPara}</p>
        <a className="email_link" href={`mailto:${contactEmail}`}>{contactEmail}</a>
        <ul className="social_links">
            <li><a id="end" href={`mailto:${contactEmail}`} aria-label="Email"><FaEnvelope aria-hidden="true" /></a></li>
            <li><a href={socialLinks[0].url} rel="noreferrer" target="_blank" aria-label="LinkedIn"><FaLinkedin aria-hidden="true" /></a></li>
            <li><a href={socialLinks[1].url} rel="noreferrer" target="_blank" aria-label="GitHub"><FaGithub aria-hidden="true" /></a></li>
            <li><a href={socialLinks[2].url} rel="noreferrer" target="_blank" aria-label="Letterboxd"><SiLetterboxd aria-hidden="true" /></a></li>
        </ul>
    </section>
);

export default Contact;
