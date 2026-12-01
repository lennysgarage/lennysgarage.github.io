import React from 'react';
import Header from './Header';
import Home from './Home';
import Projects from './Projects';
import Contact from './Contact';
import data from '../myData';
import ScrollToTop from './ScrollToTop';


const Landing = () => (
    <div className="page-shell">
        <Header name={data.name} />
        <main className="landing-content">
            <Home name={data.landingPageName} paragraph={data.landingPagePara} profileImage={data.landingPageImage} />
            <Projects featured={data.featuredProjects} projects={data.projects} />
            <Contact contactEmail={data.contactEmail} contactPara={data.contactPara} socialLinks={data.social} />
        </main>
        <ScrollToTop />
    </div>
);

export default Landing;
