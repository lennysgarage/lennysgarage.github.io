import React from "react";

const Home = ({ name, paragraph, profileImage }) => (
    <section className="homeContainer" aria-labelledby="intro-heading">
        <div>
            <h1 id="intro-heading">
                Hello, I'm <br />
                <span>{name}</span>
            </h1>
            <p>{paragraph}</p>
        </div>
        <img src={profileImage} alt={name} width="1158" height="1158" />
    </section>
);

export default Home;
