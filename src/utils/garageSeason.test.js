import fs from 'fs';
import path from 'path';
import { garageScene, sceneOn } from './garageSeason';

afterEach(() => {
    jest.useRealTimers();
    window.history.replaceState(null, '', '/');
});

test.each([
    ['01-01', 'new-year'], ['01-02', 'holidays'], ['01-06', 'holidays'], ['01-07', 'january'], ['02-29', 'february'], ['03-01', 'thaw'],
    ['06-30', 'summer'], ['07-01', 'july'], ['10-31', 'october'], ['11-30', 'flurries'], ['12-30', 'holidays'], ['12-31', 'new-year'],
])('%s shows %s', (day, name) => {
    expect(sceneOn(day).name).toBe(name);
});

test('every day of the year has light and dark art', () => {
    for (let date = new Date(Date.UTC(2028, 0, 1)); date.getUTCFullYear() === 2028; date.setUTCDate(date.getUTCDate() + 1)) {
        const scene = sceneOn(date.toISOString().slice(5, 10));
        for (const file of [scene.day, scene.night]) {
            expect(fs.existsSync(path.join('public', file))).toBe(true);
        }
    }
});

test('the date is taken in Toronto, not UTC', () => {
    jest.useFakeTimers().setSystemTime(new Date('2026-07-01T03:30:00Z'));
    expect(garageScene().name).toBe('summer');
    jest.setSystemTime(new Date('2026-07-01T04:30:00Z'));
    expect(garageScene().name).toBe('july');
});

test('?garage previews another day', () => {
    window.history.replaceState(null, '', '/?garage=02-14');
    expect(garageScene().name).toBe('february');
});
