import { render, screen, within } from '@testing-library/react';
import Landing from './Landing';

test('the garage and the project cards link to the same live projects and videos', () => {
    render(<Landing />);
    const main = within(screen.getByRole('main'));
    const destinations = [
        ['Civ5Mapper', 'https://civ5mapper.lennysgarage.workers.dev/'],
        ['Watch the Liquor Locator video', 'https://youtu.be/Y6HM_y3fnGg'],
        ['Watch the Usage Tracker video', 'https://youtu.be/BM0U5scQbhk'],
    ];
    for (const [name, url] of destinations) {
        const links = main.getAllByRole('link', { name });
        expect(links).toHaveLength(2);
        links.forEach(link => expect(link).toHaveAttribute('href', url));
    }
});

test('the project index includes each project once and links to its source', () => {
    render(<Landing />);
    const projects = screen.getByLabelText('All projects');
    const rows = within(projects).getAllByRole('listitem', { hidden: true });
    expect(screen.getByRole('button', { name: `All ${rows.length} projects` })).toBeInTheDocument();
    const sources = rows.map(row => within(row).getAllByRole('link', { hidden: true })
        .find(link => link.href.startsWith('https://github.com/lennysgarage/')).href);
    expect(new Set(sources).size).toBe(10);
});
