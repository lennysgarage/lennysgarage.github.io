import { act, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Header from './Header';

// jsdom does not implement matchMedia.
function mockSystem(matches) {
    const listeners = new Set();
    window.matchMedia = () => ({
        matches,
        addEventListener: (_, listener) => listeners.add(listener),
        removeEventListener: (_, listener) => listeners.delete(listener),
    });
    return dark => act(() => listeners.forEach(listener => listener({ matches: dark })));
}

afterEach(() => {
    delete window.matchMedia;
    document.documentElement.className = '';
});

function renderHeader() {
    render(<MemoryRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}><Header /></MemoryRouter>);
    return screen.getByRole('button', { name: 'Night mode' });
}

test.each([true, false])('starts in the system color scheme (dark: %s)', dark => {
    mockSystem(dark);
    expect(renderHeader()).toHaveAttribute('aria-pressed', String(dark));
    expect(document.documentElement.classList.contains('after-hours')).toBe(dark);
});

test('follows system changes until the visitor uses the switch', () => {
    const changeSystem = mockSystem(false);
    const button = renderHeader();
    changeSystem(true);
    expect(button).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(button);
    expect(button).toHaveAttribute('aria-pressed', 'false');
    changeSystem(false);
    changeSystem(true);
    expect(button).toHaveAttribute('aria-pressed', 'false');
});
