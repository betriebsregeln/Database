import test from 'node:test';
import assert from 'node:assert/strict';
import {namelistDraft,namelistRows} from './dist/namenslisten-stand.mjs';
test('Entwurf geht an das belegte Profil, nur fehlende Titel bei Teilstand',()=>{
 const u=new URL(namelistDraft(7083,'dienstvereinbarung',true));
 assert.equal(u.pathname,'/anfrage-stellen/an/7083/');
 assert.match(u.searchParams.get('body'),/fehlen/);
 assert.equal(namelistDraft('../25','dienstvereinbarung'),'');
 assert.equal(namelistDraft(7083,'constructor'),'');
});
test('Vollständige Liste hat Fundstelle und keinen Anfrage-Button; unbekannt ist nicht nicht vorhanden',()=>{
 const rows=namelistRows({fragdenstaat_id:7083,namenslisten_v2:[{regeltyp:'dienstvereinbarung',status:'vollstaendig',fundstelle:'https://fragdenstaat.de/anfrage/xyz/'}]});
 assert.equal(rows[0].draft,'');
 assert.match(rows[1].statusText,/Kein Listenstand/);
 assert.equal(rows[1].documented,false);
 assert.equal(namelistRows({}) .length,0);
});
test('Nichtgeltung, Widerspruch und unbekannter Stand bleiben getrennt',()=>{
 const source='https://example.org/beleg';
 const data={fragdenstaat_id:7083,
   'hat_regeltypen.regeltyp':['rahmendienstvereinbarung'],
   'hat_regeltypen_nicht.regeltyp':['dienstvereinbarung','rahmendienstvereinbarung'],
   regeltyp_belege:{rahmendienstvereinbarung:source},
   regeltyp_negativbelege:{dienstvereinbarung:source,rahmendienstvereinbarung:source}};
 const rows=namelistRows(data), item=typ=>rows.find(r=>r.type===typ);
 assert.equal(item('dienstvereinbarung').statusText,'Gilt nachweislich nicht');
 assert.equal(item('dienstvereinbarung').negativeEvidence,source);
 assert.equal(item('dienstvereinbarung').draft,'');
 assert.equal(item('rahmendienstvereinbarung').statusText,'Widersprüchliche Belege');
 assert.equal(item('rahmendienstvereinbarung').evidence,source);
 assert.match(item('dienstanweisung').statusText,/Kein Listenstand/);
 assert.equal(item('dienstanweisung').negative,undefined);
});
