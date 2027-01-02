// The app as HTML, for scripts/prerender.js. Never sent to the browser.
import { Writable } from 'stream';
import { renderToPipeableStream } from 'react-dom/server';
import { StaticRouter } from 'react-router-dom/server';
import App from './App';

export { noteUrl } from './components/NotesLayout';

export function render(path, data) {
  return new Promise((resolve, reject) => {
    let html = '';
    const output = new Writable({
      write(chunk, _, done) {
        html += chunk;
        done();
      },
      final(done) {
        resolve(html);
        done();
      },
      decodeStrings: false,
    });
    const { pipe } = renderToPipeableStream(
      <StaticRouter location={path}>
        <App {...data} />
      </StaticRouter>,
      {
        // Keep long notes in place instead of moving them in with a script.
        progressiveChunkSize: Infinity,
        onAllReady: () => pipe(output),
        onError: reject,
      }
    );
  });
}
