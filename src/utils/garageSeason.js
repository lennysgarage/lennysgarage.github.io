// The garage follows the calendar in Toronto, wherever the visitor is.
// Each scene runs from its date until the next one starts. The art comes from
// scripts/build-garage-seasons.py.
const SCENES = [
    ['01-02', 'holidays', 'Snow covers the roof, with a wreath and a string of lights.'],
    ['01-07', 'january', 'Deep snow covers the roof, and a snowman stands by the driveway.'],
    ['02-01', 'february', 'Snow is piled high on the roof, with long icicles and a snowman by the driveway.'],
    ['03-01', 'thaw', 'The snow is melting into puddles, and so is the snowman.'],
    ['03-20', 'early-spring', 'Crocuses are up, and the trees are budding.'],
    ['04-22', 'blossom', 'The cherry tree is in full bloom.'],
    ['05-12', 'late-spring', 'Tulips are out, and the trees are bright green.'],
    ['06-10', 'summer', 'The trees are green, and the garden is in flower.'],
    ['07-01', 'july', 'A Canadian flag hangs above the door.'],
    ['08-01', 'august', 'Tall sunflowers grow in the garden.'],
    ['09-10', 'september', 'The leaves are starting to turn.'],
    ['10-01', 'october', 'The trees are red and gold, and there are pumpkins by the door.'],
    ['11-01', 'november', 'Most of the leaves are down and raked into a pile.'],
    ['11-20', 'flurries', 'The first snow dusts the roof.'],
    ['12-01', 'december', 'There is fresh snow, a wreath, and a string of lights.'],
    ['12-16', 'holidays', 'Snow covers the roof, with a wreath and a string of lights.'],
    ['12-31', 'new-year', 'Fireworks burst over the snowy roof, a banner says Happy New Year, and the cat wears a party hat.'],
];

function torontoDay(date) {
    const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Toronto', month: '2-digit', day: '2-digit' })
        .formatToParts(date);
    const get = type => parts.find(part => part.type === type).value;
    return `${get('month')}-${get('day')}`;
}

export function sceneOn(day) {
    // January 1 comes before the first entry, so it keeps the New Year scene.
    const [, name, alt] = SCENES.filter(([start]) => start <= day).pop() ?? SCENES[SCENES.length - 1];
    const path = name === 'summer' ? '/art/garage' : `/art/seasons/${name}`;
    return { name, alt, day: `${path}.png`, night: `${path}-night.png` };
}

// Add ?garage=02-14 to the URL to preview another day.
export function garageScene() {
    const preview = new URLSearchParams(window.location.search).get('garage');
    return sceneOn(/^\d\d-\d\d$/.test(preview) ? preview : torontoDay(new Date()));
}
