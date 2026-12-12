export async function ladeKatalog(path='./daten.json.gz'){
 const response=await fetch(path);
 if(!response.ok)throw Error('Daten nicht erreichbar');
 const raw=await response.arrayBuffer();
 const signature=new Uint8Array(raw,0,Math.min(2,raw.byteLength));
 const parsed=signature[0]===31&&signature[1]===139 ? await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).json() : JSON.parse(new TextDecoder().decode(raw));
 if(!Array.isArray(parsed.eintraege)||!parsed.eintraege.length)throw Error('Keine Einträge');
 return parsed;
}
