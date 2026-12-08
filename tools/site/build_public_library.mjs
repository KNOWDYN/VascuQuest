// Deterministically generate crawlable pages and sitemap from the public registry.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
const site=path.resolve(path.dirname(fileURLToPath(import.meta.url)),"../../site");
const read=p=>JSON.parse(fs.readFileSync(path.join(site,p),"utf8"));
function renderPublic(registry,graph,data){
 const {base,repository,pages}=registry, bySlug=Object.fromEntries(pages.map(p=>[p.slug,p])), byId=Object.fromEntries(graph["@graph"].map(n=>[n["@id"],n])), out={};
 const esc=x=>String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
 const j=x=>JSON.stringify(x,null,2).replaceAll("<","\\u003c");
 const ref=x=>base+"#"+x;
 for(const p of pages){
  const prefix="../".repeat(p.slug.split("/").length), link=s=>prefix+s+"/", url=base+p.slug+"/", pg=byId[ref("page-"+p.slug.replaceAll("/","-"))], entity=byId[ref(p.entity)];
  // Resolve local reference closure; omit out-of-page navigation/index edges.
  const scopedNodes=new Map();
  const project=node=>{
   const copy=JSON.parse(JSON.stringify(node));
   if(copy["@id"]===ref("website"))delete copy.hasPart;
   if(copy["@id"]===ref("software")){
    delete copy.about;
    if(entity["@id"]!==copy["@id"]){delete copy.citation;delete copy.hasPart;delete copy.featureList;}
   }
   if(copy["@id"]===ref("scientific-capabilities"))delete copy.hasDefinedTerm;
   if(copy.subjectOf?.["@id"]&&copy.subjectOf["@id"]!==pg["@id"])delete copy.subjectOf;
   return copy;
  };
  const follow=value=>{
   if(!value||typeof value!=="object")return;
   if(value["@id"]&&Object.keys(value).length===1){visit(value["@id"]);return;}
   for(const child of Object.values(value))follow(child);
  };
  const visit=id=>{
   if(scopedNodes.has(id))return;
   if(!byId[id])throw new Error("Unknown local entity: "+id);
   const node=project(byId[id]);
   scopedNodes.set(id,node);
   for(const [key,value] of Object.entries(node))if(key!=="@id")follow(value);
  };
  scopedNodes.set(pg["@id"],project(pg));
  visit(entity["@id"]);
  for(const [key,value] of Object.entries(scopedNodes.get(pg["@id"])))if(key!=="@id")follow(value);
  const scoped={"@context":graph["@context"],"@graph":[...scopedNodes.values()]};
  const authorContext=p.authorContext?'<section><h2>Related author research</h2><p>For scientific context beyond the documented software methods, see <a href="'+esc(p.authorContext.url)+'">'+esc(p.authorContext.title)+'</a> on the author’s research website. The guide and software have distinct evidence and validation scopes.</p></section>':"";
  let table="";
  if(p.slug==="cardioacoustics"){
   table=`<section class="research-data" aria-labelledby="data-heading"><h2 id="data-heading">Archived 18 Hz pressure response</h2><p>Median absolute local pressure phasor magnitude (Pa), WP2/A2, ${data.subjects} virtual subjects. Values are read from the unchanged public JSON.</p><div class="research-table-scroll" tabindex="0" role="region" aria-label="Archived pressure-response table"><table><caption>Median pressure phasor magnitude (Pa) by arterial site and modelled wall state</caption><thead><tr><th scope="col">Arterial site</th><th scope="col">Healthy</th><th scope="col">Partially stiffened</th><th scope="col">Stiffened</th></tr></thead><tbody>${data.sites.map(s=>`<tr><th scope="row">${esc(s.label)}</th>${s.states.map(t=>`<td>${t.p50.toFixed(1)}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p><a href="${prefix}assets/cardioacoustics-dashboard.json">Inspect the public JSON dataset</a> · <a href="${prefix}#laboratory">Open the interactive Research Signal Explorer</a>.</p><p class="research-fine">Source archive: ${esc(data.archive)}. Recorded source SHA-256: <code>${esc(data.sha256)}</code>. The original archive is not distributed here; no independent DOI or licence is asserted for the summary.</p></section>`;
  }
  const extras=p.slug==="datasets/pwdb"?`<p><a href="https://doi.org/10.5281/zenodo.3275625">Original PWDB record</a> · <a href="https://opendatacommons.org/licenses/pddl/1.0/">PDDL 1.0 licence</a>.</p>`:p.slug==="citation"?`<p><a href="${repository}/releases/tag/v1.0.0">Current release</a> · <a href="https://doi.org/10.13140/rg.2.2.26784.96004">Historical DOI</a> · <a href="https://doi.org/10.5281/zenodo.3275625">PWDB DOI</a> · <a href="${repository}/blob/main/CITATION.cff">Repository citation record</a>.</p>`:p.slug==="documentation"?`<p><a href="${repository}/releases/tag/v1.0.0">Official release</a> · <a href="${repository}">Source code and installation</a>.</p>`:"";
  out[p.slug+"/index.html"]=`<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6f7f5">
  <meta name="description" content="${esc(p.description)}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="${url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="VascuQuest">
  <meta property="og:title" content="${esc(p.title)}">
  <meta property="og:description" content="${esc(p.description)}">
  <meta property="og:url" content="${url}">
  <meta property="og:image" content="${base}assets/social-preview.png?v=vq-identity-1">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="VascuQuest computational vascular science visual identity">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${esc(p.title)}">
  <meta name="twitter:description" content="${esc(p.description)}">
  <meta name="twitter:image" content="${base}assets/social-preview.png?v=vq-identity-1">
  <title>${esc(p.title)} | VascuQuest</title>
  <link rel="icon" href="${prefix}assets/favicon.svg?v=vq-identity-1" type="image/svg+xml">
  <link rel="alternate" type="application/ld+json" title="VascuQuest public knowledge graph" href="${prefix}knowledge-graph.jsonld">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="${prefix}styles.css?v=public-qualification-3-final">
  <script type="application/ld+json">${j(scoped)}</script>
</head>
<body class="research-page">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="research-header"><div class="container research-header-inner">
    <a class="brand" href="${prefix}" aria-label="VascuQuest home"><span class="brand-symbol" aria-hidden="true"><img src="${prefix}assets/favicon.svg" width="64" height="64" alt=""></span><span class="brand-lockup"><strong>VascuQuest</strong><small>COMPUTATIONAL VASCULAR SCIENCE</small></span></a>
    <nav aria-label="Primary navigation"><a href="${prefix}#laboratory">Research explorer</a><a href="${link("documentation")}">Research library</a><a href="${link("citation")}">Citation</a><a href="${repository}">GitHub ↗</a></nav>
  </div></header>
  <main id="main">
    <div class="research-masthead"><div class="container">
      <nav class="research-breadcrumb" aria-label="Breadcrumb"><a href="${prefix}">VascuQuest</a><span aria-hidden="true">/</span>${p.slug==="documentation"?"<span aria-current=\"page\">Research library</span>":`<a href="${link("documentation")}">Research library</a><span aria-hidden="true">/</span><span aria-current="page">${esc(p.title.split(":")[0])}</span>`}</nav>
      <p class="kicker">VASC UQUEST / RESEARCH LIBRARY / V1.0</p>
      <h1>${esc(p.title)}</h1><p class="research-deck">${esc(p.description)}</p>
    </div></div>
    <div class="container research-body">
      <article aria-label="Scientific overview">
        ${p.sections.map(([title,body],i)=>`<section id="section-${i+1}"><h2>${esc(title)}</h2><p>${esc(body)}</p></section>`).join("\n        ")}
        ${table}${extras}${authorContext}
        <section class="research-boundary"><h2>Scientific scope and limitations</h2><p>${esc(p.limit)}</p><a href="${link("scientific-integrity")}">Read the scientific integrity framework</a></section>
      </article>
      <aside class="research-rail" aria-label="Technical references and related research">
        <h2>Authoritative documentation</h2><p>Original repository contracts remain authoritative.</p>
        <ul>${p.docs.map(d=>`<li><a href="${repository}/blob/main/docs/${d}.md">${esc(d.replaceAll("_"," "))} ↗</a></li>`).join("")}</ul>
        <h2>Related research</h2><ul>${p.related.map(s=>`<li><a href="${link(s)}">${esc(bySlug[s].title.split(":")[0])}</a></li>`).join("")}</ul>
        <a class="research-rail-cta" href="${prefix}#laboratory">Explore archived research signals →</a>
      </aside>
    </div>
    <section class="research-directory" aria-labelledby="directory-title"><div class="container"><h2 id="directory-title">Research library</h2><div class="research-directory-grid">${pages.filter(x=>x.slug!==p.slug).map(x=>`<a href="${link(x.slug)}"><strong>${esc(x.title.split(":")[0])}</strong><span>${esc(x.description)}</span></a>`).join("")}</div></div></section>
  </main>
  <footer class="site-footer"><div class="container footer-top"><a class="footer-brand" href="${prefix}">VascuQuest<span> / KNOWDYN</span></a><div><a href="${link("documentation")}">Research library</a><a href="${link("citation")}">Citation</a><a href="${prefix}knowledge-graph.jsonld">Knowledge graph</a><a href="${repository}/blob/main/LICENSE">Software: Apache-2.0</a></div></div><div class="container footer-bottom"><span>© 2026 KNOWDYN LTD · RESEARCH SOFTWARE</span><span>IN SILICO · NOT FOR CLINICAL DECISIONS</span></div></footer>
</body>
</html>
`.replace("VASC UQUEST","VASCUQUEST");
 }
 out["sitemap.xml"]=`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${[base,...pages.map(p=>base+p.slug+"/")].map(u=>`  <url><loc>${u}</loc></url>`).join("\n")}\n</urlset>\n`;
 return out;
}
const output=renderPublic(read("research-library.json"),read("knowledge-graph.jsonld"),read("assets/cardioacoustics-dashboard.json"));
const check=process.argv.includes("--check");
for(const [name,content] of Object.entries(output)){const file=path.join(site,name);if(check){if(!fs.existsSync(file)||fs.readFileSync(file,"utf8")!==content)throw new Error("Stale generated file: "+name);}else{fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,content);}}
console.log("PASS: "+Object.keys(output).length+" generated public files "+(check?"verified":"written"));
