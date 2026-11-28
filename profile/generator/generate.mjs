#!/usr/bin/env node
/**
 * Generate the visual-only GitHub profile artwork.
 * Run: node profile/generator/generate.mjs
 */
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const d = JSON.parse(await readFile(path.join(root, "data.json"), "utf8"));
const esc = (s) => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&apos;");

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="650" viewBox="0 0 1200 650" role="img" aria-labelledby="title desc">
<title id="title">${esc(d.name)} — Personal Profile</title>
<desc id="desc">A minimal, atmospheric personal profile artwork inspired by geometry, spatial systems and digital networks.</desc>
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#030907"/><stop offset=".48" stop-color="#071b12"/><stop offset="1" stop-color="#020605"/></linearGradient>
 <radialGradient id="halo"><stop stop-color="#00e676" stop-opacity=".20"/><stop offset=".48" stop-color="#00a95c" stop-opacity=".07"/><stop offset="1" stop-color="#00a95c" stop-opacity="0"/></radialGradient>
 <linearGradient id="stroke"><stop stop-color="#00e676" stop-opacity="0"/><stop offset=".5" stop-color="#55f49a" stop-opacity=".9"/><stop offset="1" stop-color="#00e676" stop-opacity="0"/></linearGradient>
 <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#4cff9a" stroke-opacity=".055" stroke-width="1"/></pattern>
 <filter id="blur"><feGaussianBlur stdDeviation="30"/></filter>
 <filter id="glow"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="1200" height="650" rx="18" fill="url(#bg)"/>
<rect width="1200" height="650" rx="18" fill="url(#grid)"/>
<ellipse cx="890" cy="300" rx="340" ry="280" fill="url(#halo)"/>
<circle cx="890" cy="300" r="190" fill="none" stroke="#1b8e56" stroke-opacity=".18"/>
<circle cx="890" cy="300" r="245" fill="none" stroke="#1b8e56" stroke-opacity=".12" stroke-dasharray="2 9"/>
<circle cx="890" cy="300" r="300" fill="none" stroke="#1b8e56" stroke-opacity=".09"/>
<g transform="translate(890 300)" fill="none" stroke="#39e88a">
 <ellipse rx="250" ry="92" transform="rotate(-28)" stroke-opacity=".35"/>
 <ellipse rx="250" ry="92" transform="rotate(48)" stroke-opacity=".22"/>
 <ellipse rx="250" ry="92" transform="rotate(108)" stroke-opacity=".18"/>
 <circle r="5" fill="#6dffae" stroke="none" filter="url(#glow)"/>
 <circle cx="218" cy="-96" r="4" fill="#6dffae" stroke="none"/>
 <circle cx="-150" cy="170" r="3" fill="#6dffae" stroke="none"/>
 <circle cx="-205" cy="-110" r="3" fill="#6dffae" stroke="none"/>
</g>
<g fill="#50ef9a" opacity=".38">
 <circle cx="730" cy="90" r="1.5"/><circle cx="1050" cy="130" r="1.2"/><circle cx="1090" cy="480" r="1.6"/>
 <circle cx="760" cy="520" r="1.2"/><circle cx="990" cy="560" r="1.2"/><circle cx="650" cy="260" r="1.1"/>
 <circle cx="1140" cy="250" r="1.3"/><circle cx="820" cy="190" r="1.1"/>
</g>
<path d="M70 70H1130" stroke="url(#stroke)" stroke-width="1"/>
<text x="76" y="105" fill="#70e6a2" font-family="monospace" font-size="12" letter-spacing="3">${esc(d.eyebrow)}</text>
<text x="74" y="292" fill="#e9fff1" font-family="Arial,Helvetica,sans-serif" font-size="86" font-weight="700" letter-spacing="-2">${esc(d.name)}</text>
<path d="M80 326H610" stroke="url(#stroke)" stroke-width="2"/>
<text x="80" y="382" fill="#72efa8" font-family="monospace" font-size="17" letter-spacing="2">${esc(d.headline)}</text>
<text x="80" y="428" fill="#b3d9c1" font-family="Arial,Helvetica,sans-serif" font-size="17">${esc(d.statement)}</text>
<text x="80" y="560" fill="#55c987" font-family="monospace" font-size="11" letter-spacing="2">${esc(d.signature)}</text>
<text x="1120" y="560" text-anchor="end" fill="#397d58" font-family="monospace" font-size="10" letter-spacing="2">LYC6  /  EST. IN PROGRESS</text>
<path d="M70 590H1130" stroke="url(#stroke)" stroke-width="1"/>
<text x="76" y="620" fill="#397d58" font-family="monospace" font-size="10" letter-spacing="2">PERSONAL PROFILE INTERFACE</text>
<text x="1124" y="620" text-anchor="end" fill="#397d58" font-family="monospace" font-size="10" letter-spacing="2">BUILD · EXPLORE · CONNECT</text>
</svg>`;
await writeFile(path.join(root, "profile.svg"), svg, "utf8");
console.log("Generated profile/profile.svg");
