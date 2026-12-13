import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const read=file=>readFileSync(new URL('./dist/'+file,import.meta.url),'utf8');

test('Genau eine globale Kopfsuche pro Seite, auch ohne JavaScript absendbar',()=>{
 for(const page of ['index.html','stelle.html','datenfelder.html']){
   const html=read(page),header=html.match(/<header class="site-header">([\s\S]*?)<\/header>/)?.[1];
   assert.ok(header,page);
   assert.match(header,/<form role="search" id="searchform"[^>]+action="\.\/" method="get">/);
   assert.match(header,/<label[^>]+for="suche">Stellen und Regeln suchen<\/label>/);
   assert.match(header,/<input id="suche" name="q" type="search"/);
   assert.equal((html.match(/id="searchform"/g)||[]).length,1);
 }
});

test('Sticky-Header auf Desktop und eigene Suchzeile auf schmalen Geräten',()=>{
 const css=read('stil.css');
 assert.match(css,/\.site-header\{position:sticky;inset-block-start:0;z-index:20\}/);
 assert.match(css,/\.site-header \.site-search\{grid-column:1 \/ -1;grid-row:2\}/);
 assert.match(css,/scroll-padding-block-start/);
});

test('Die Startseite verwendet dieselbe Form für Live-Suche und Filter',()=>{
 const src=read('app.mjs');
 assert.match(src,/\$\('searchform'\)\.addEventListener\('submit'/);
 assert.match(src,/\$\('suche'\)\.addEventListener\('input'/);
});
