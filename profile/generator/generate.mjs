#!/usr/bin/env node
/**
 * LYC6 GitHub Profile SVG generator
 * Run from this directory: node generate.mjs
 */
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const data = JSON.parse(await readFile(path.join(root, "data.json"), "utf8"));
const esc = (s) => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&apos;");
const focus = data.focus.map((x,i) => {
  const xx = 54 + i*374;
  return `<g><rect x="${xx}" y="432" width="348" height="112" rx="10" class="panel"/><text x="${xx+20}" y="460" class="micro green">DIRECTIVE_${esc(x.code)}</text><text x="${xx+20}" y="492" class="focus">${esc(x.title)}</text><text x="${xx+20}" y="519" class="small muted">${esc(x.detail)}</text></g>`;
}).join("");
const projects = data.projects.map((p,i) => {
  const col=i%3, row=Math.floor(i/3), x=54+col*374, y=614+row*154;
  return `<a href="${esc(p.url)}" target="_blank"><g><rect x="${x}" y="${y}" width="348" height="132" rx="10" class="panel clickable"/><text x="${x+20}" y="${y+28}" class="micro green">NODE_${esc(p.code)} / ${esc(p.category)}</text><text x="${x+20}" y="${y+65}" class="project">${esc(p.title)}</text><text x="${x+20}" y="${y+94}" class="small muted">${esc(p.detail)}</text><text x="${x+20}" y="${y+116}" class="micro green">OPEN REPOSITORY ↗</text></g></a>`;
}).join("");
const tools = data.tools.map((t,i)=> {
  const x=74+(i%3)*170, y=1080+Math.floor(i/3)*42;
  return `<g><rect x="${x}" y="${y}" width="148" height="28" rx="5" fill="#0a2415" stroke="#176b3d"/><text x="${x+74}" y="${y+19}" text-anchor="middle" class="micro light">${esc(t)}</text></g>`;
}).join("");
const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="1190" viewBox="0 0 1200 1190" role="img" aria-labelledby="title desc">
<title id="title">${esc(data.name)} — Profile</title><desc id="desc">A unified profile interface featuring identity, focus areas, featured projects and tools.</desc>
<defs>
 <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#020805"/><stop offset=".55" stop-color="#07190f"/><stop offset="1" stop-color="#020906"/></linearGradient>
 <linearGradient id="line"><stop stop-color="#00e676" stop-opacity="0"/><stop offset=".5" stop-color="#00e676"/><stop offset="1" stop-color="#00e676" stop-opacity="0"/></linearGradient>
 <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#0b6337" stroke-opacity=".20"/></pattern>
 <style>
 text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}
 .panel{fill:#06170d;stroke:#176b3d;stroke-opacity:.9}
 .green{fill:#55ef98}.light{fill:#dffff0}.muted{fill:#91bda0}
 .micro{font-size:11px;letter-spacing:1.3px}.small{font-size:12px}
 .focus{font-size:18px;font-weight:700;fill:#e3ffec}
 .project{font-size:22px;font-weight:700;fill:#e3ffec}
 .clickable{transition:stroke .2s}
 a:hover .clickable{stroke:#00e676;stroke-width:2}
 </style>
</defs>
<rect width="1200" height="1190" rx="18" fill="url(#bg)"/><rect width="1200" height="1190" rx="18" fill="url(#grid)"/><rect x="1" y="1" width="1198" height="1188" rx="18" fill="none" stroke="#168d49"/>
<rect width="1200" height="48" rx="18" fill="#091b11"/><path d="M0 48H1200" stroke="#168d49"/>
<circle cx="27" cy="24" r="6" fill="#ff5f57"/><circle cx="49" cy="24" r="6" fill="#febc2e"/><circle cx="71" cy="24" r="6" fill="#28c840"/>
<text x="600" y="30" text-anchor="middle" class="micro green" letter-spacing="4">LYC6 // PERSONAL PROFILE INTERFACE</text><text x="1145" y="30" text-anchor="end" class="micro green">SYS.ONLINE</text>
<rect x="54" y="76" width="1092" height="302" rx="12" fill="#04130b" fill-opacity=".94" stroke="#176b3d"/>
<text x="82" y="112" class="micro green">IDENTITY / ACCESS NODE 001</text>
<text x="78" y="194" fill="#e3ffec" font-family="Arial,sans-serif" font-size="66" font-weight="700" letter-spacing="2">${esc(data.name)}</text>
<path d="M82 214H760" stroke="url(#line)" stroke-width="2"/>
<text x="84" y="252" class="light" font-size="15" letter-spacing="1.2">${esc(data.tagline)}</text>
<text x="84" y="286" class="green" font-size="13">&gt; ${esc(data.intro)}_</text>
<text x="84" y="333" class="micro muted">BUILD / EXPLORE / CONNECT</text>
<rect x="830" y="105" width="284" height="224" rx="9" fill="#061b0e" stroke="#176b3d"/>
<text x="854" y="140" class="micro green">SYSTEM PROFILE</text><circle cx="1080" cy="135" r="5" fill="#00e676"/>
<text x="854" y="180" class="micro green">$ whoami</text><text x="854" y="204" class="light" font-size="14">Urban engineer / creator</text>
<text x="854" y="244" class="micro green">$ interests</text><text x="854" y="268" class="light" font-size="13">Cities · Data · Technology</text>
<text x="854" y="304" class="micro muted">CONTINUOUSLY BUILDING</text>
<text x="58" y="414" class="green" font-size="15" letter-spacing="3">01 // ACTIVE DIRECTIVES</text><path d="M54 420H1146" stroke="#176b3d"/>
${focus}
<text x="58" y="586" class="green" font-size="15" letter-spacing="3">02 // PROJECT DATABASE</text><text x="1142" y="586" text-anchor="end" class="micro muted">06 FEATURED NODES</text><path d="M54 596H1146" stroke="#176b3d"/>
${projects}
<rect x="54" y="966" width="1092" height="154" rx="10" fill="#04130b" stroke="#176b3d"/>
<text x="78" y="1002" class="green" font-size="14" letter-spacing="2">03 // TOOLCHAIN</text>
${tools}
<path d="M78 1148H1122" stroke="url(#line)" stroke-width="2"/>
<a href="${esc(data.links.website)}"><text x="80" y="1174" class="micro green">LYC6.COM ↗</text></a>
<a href="${esc(data.links.github)}"><text x="1120" y="1174" text-anchor="end" class="micro green">GITHUB.COM/YICONG L1 ↗</text></a>
</svg>`;
await writeFile(path.join(root, "profile.svg"), svg, "utf8");
console.log("Generated profile/profile.svg");
