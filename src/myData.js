export const contactEmail = 'lennysgarage1@gmail.com';
export const social = {
    github: 'https://github.com/lennysgarage',
    linkedin: 'https://www.linkedin.com/in/jonathan-marcantonio/',
    letterboxd: 'https://letterboxd.com/lennysgarage/',
};

export const featuredProjects = [
    {
        title: 'Civ5Mapper',
        short: 'Turn a Civilization V save file into a map you can share.',
        repo: 'Civ5Mapper',
        url: 'https://civ5mapper.lennysgarage.workers.dev/',
        icon: 'mapper',
        hotspot: 'map',
    },
    {
        title: 'Liquor Locator',
        short: 'A compass that points to the nearest bar.',
        repo: 'liquor-locator',
        url: 'https://youtu.be/Y6HM_y3fnGg',
        video: true,
        icon: 'locator',
        hotspot: 'compass',
    },
    {
        title: 'Usage Tracker',
        short: 'A desk display for my AI spending. It chimes when GitHub goes down.',
        repo: 'usage-tracker',
        url: 'https://youtu.be/BM0U5scQbhk',
        video: true,
        icon: 'tracker',
        hotspot: 'display',
    },
];

export const filmProjects = [
    {
        title: 'Letterboxd Higher/Lower',
        short: 'Guess which film has the higher rating.',
        repo: 'letterboxd-higherlower',
        url: 'https://letterboxd-higherlower.pages.dev/',
    },
    {
        title: 'Plexboxd',
        short: 'Put Letterboxd ratings next to the movies in Plex.',
        repo: 'Plexboxd',
        url: 'https://chromewebstore.google.com/detail/plexboxd/nofkoinidebfleimhjmilhhbbecaalhh',
    },
    {
        title: 'Letterboxd Picker',
        short: 'Let a random draw settle movie night.',
        repo: 'letterboxd-picker',
        url: 'https://willowy-cucurucho-2a592f.netlify.app/',
    },
    {
        title: 'Letterboxd Scraper',
        short: 'Download a public list or watchlist.',
        repo: 'letterboxd-scraper',
        url: 'https://taupe-lollipop-099fa5.netlify.app/',
    },
];

export const allProjects = [
    ...featuredProjects,
    ...filmProjects,
    {
        title: 'WikiLink',
        short: 'Make a URL absurdly long with a Wikipedia article.',
        repo: 'WikiLink',
        url: 'https://tender-shaw-eff2a3.netlify.app/',
    },
    {
        title: 'Discord Memories',
        short: 'Find old messages in a Discord server.',
        repo: 'DiscordMemories',
    },
    {
        title: 'Promptanary',
        short: 'Guess the prompt behind an AI-generated picture.',
        repo: 'pictionary-ai',
        url: 'https://promptanary.lennysgarage.com/',
    },
    {
        title: 'PyJaC-IEEE',
        short: 'Convert between decimal numbers and IEEE 754 floats.',
        repo: 'PyJaC-IEEE',
    },
];
