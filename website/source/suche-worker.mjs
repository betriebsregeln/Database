import {ladeKatalog} from './katalog.mjs';
import {catalog,index,run} from './suche-core.mjs';
let records;
async function load(){
 const {eintraege,...meta}=await ladeKatalog();
 const fields=catalog(eintraege);
 const indexed=index(eintraege);
 postMessage({type:'ready',meta,fields});
 return indexed;
}
self.onmessage=async({data})=>{
 try{
  records??=load();
  const indexed=await records;
  postMessage({type:'result',id:data.id,...run(indexed,data.params)});
 }catch{postMessage({type:'error',id:data.id});}
};
