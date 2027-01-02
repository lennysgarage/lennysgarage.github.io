// The garage follows the calendar in Toronto, wherever the visitor is.
// Each scene runs from its date until the next one starts. The art comes from
// scripts/build-garage-seasons.py.
const SCENES = [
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
];

// These replace the scene above for a day or two.
const SPECIAL_DAYS = [
    [['02-14'], 'valentines', 'Paper hearts hang across the front, someone has drawn a heart in the snow on the roof, and a snowman holds a rose.'],
    [['07-01'], 'canada-day', 'Fireworks burst above the trees, there are Canadian flags and red and white bunting, and the cat wears a party hat.'],
    [['10-30', '10-31'], 'halloween', 'Bats fly overhead, a ghost peers out of the window, there are jack-o\'-lanterns on the driveway, and the cat wears a witch hat.'],
    [['12-24', '12-25'], 'christmas', 'Snow covers the roof, and there are presents around a small Christmas tree on the driveway.'],
    [['12-31', '01-01'], 'new-year', 'Fireworks burst over the snowy roof, a banner says Happy New Year, and the cat wears a party hat.'],
];

const GARAGE = 'A pixel art garage with a map on the monitor, a desk display, and a compass on the wall. A ginger cat naps in the driveway.';

function torontoDay(date) {
    const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Toronto', month: '2-digit', day: '2-digit' })
        .formatToParts(date);
    const get = type => parts.find(part => part.type === type).value;
    return `${get('month')}-${get('day')}`;
}

export function sceneOn(day) {
    // Early January comes before the first entry, so it keeps the holiday scene.
    const [, name, alt] = SPECIAL_DAYS.find(([days]) => days.includes(day))
        ?? SCENES.filter(([start]) => start <= day).pop() ?? SCENES[SCENES.length - 1];
    const path = name === 'summer' ? '/art/garage' : `/art/seasons/${name}`;
    return { name, alt: `${GARAGE} ${alt}`, day: `${path}.webp`, night: `${path}-night.webp` };
}

// Add ?garage=02-14 to the URL to preview another day.
export function garageScene() {
    const preview = new URLSearchParams(window.location.search).get('garage');
    return sceneOn(/^\d\d-\d\d$/.test(preview) ? preview : torontoDay(new Date()));
}
