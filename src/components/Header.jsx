import React from "react";
import { Link, NavLink } from "react-router-dom";
import { HashLink } from "react-router-hash-link";

const Header = ({ name }) => (
    <header className="headerContainer">
        <Link to="/">{name}.</Link>
        <nav aria-label="Main navigation">
            <ul>
                <li><NavLink to="/blog">notes</NavLink></li>
                <li><a href="/assets/Jonathan_Marcantonio_Resume.pdf" target="_blank" rel="noreferrer">resume</a></li>
                <li><HashLink smooth to="/#projects">projects</HashLink></li>
                <li><HashLink smooth to="/#contact">contact</HashLink></li>
            </ul>
        </nav>
    </header>
);

export default Header;
