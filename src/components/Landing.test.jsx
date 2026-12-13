import { fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Header from './Header';
import Landing from './Landing';

// jsdom does not implement native modal dialogs.
beforeAll(() => {
    HTMLDialogElement.prototype.showModal = function () {
        this.setAttribute('open', '');
    };
});

afterAll(() => {
    delete HTMLDialogElement.prototype.showModal;
});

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

test.each(['Projects', 'All 10 projects'])('%s opens the full project index with source links', name => {
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><Header /><Landing /></MemoryRouter>);
    fireEvent.click(screen.getByRole('button', { name }));
    const projects = screen.getByRole('dialog', { name: 'All projects' });
    const rows = within(projects).getAllByRole('listitem');
    expect(rows).toHaveLength(10);
    const sources = rows.map(row => within(row).getAllByRole('link')
        .find(link => link.href.startsWith('https://github.com/lennysgarage/')).href);
    expect(new Set(sources).size).toBe(10);
});
