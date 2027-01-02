import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from "react-router-dom";
import './index.css';
import App from './App';
import reportWebVitals from './reportWebVitals';

const container = document.getElementById('root');
const pageData = document.getElementById('page-data');
const app = (
  <BrowserRouter>
    <App {...(pageData && JSON.parse(pageData.textContent))} />
  </BrowserRouter>
);

// scripts/prerender.js fills in the page at build time. It is empty in development,
// and for addresses that have no page of their own.
if (container.hasChildNodes()) {
  ReactDOM.hydrateRoot(container, app);
} else {
  ReactDOM.createRoot(container).render(app);
}

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();
