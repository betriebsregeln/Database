const v2='https://betriebsregeln2.franktoffee16.chatgpt.site/#/fds-';
const fds='https://fragdenstaat.de/anfrage/';
export const entdecken=Object.freeze([
 {art:'Stelle',info:'Bund',stellen_id:'bs158',titel:'Bundesagentur für Arbeit',text:'Fachliche Weisungen etwa zu Reha, Arbeitsförderung und Grundsicherung.',url:v2+'250',aktion:'Stelle ansehen'},
 {art:'Anfrage',info:'Volltext veröffentlicht',titel:'KI im Bundesverwaltungsgericht',text:'Die veröffentlichte Dienstanweisung zeigt, wie das Gericht den dienstlichen KI-Einsatz regelt.',url:fds+'dienstanweisung-fuer-die-dienstliche-nutzung-von-ki-systemen/',aktion:'Vorgang bei FragDenStaat'},
 {art:'Stelle',info:'Hamburg',stellen_id:'bs2167',titel:'Universität Hamburg',text:'Dienstvereinbarungen etwa zu Fortbildung und betrieblichem Eingliederungsmanagement.',url:v2+'4020',aktion:'Stelle ansehen'},
 {art:'Anfrage',info:'Namensliste veröffentlicht',titel:'Hamburger Regelungen nach § 93',text:'Die Wissenschaftsbehörde nennt in ihrer Antwort auch behördenübergreifende Vereinbarungen.',url:fds+'namen-dienstvereinbarungen-behoerde-fuer-wissenschaft-forschung-und-gleichstellung/#nachricht-1174361',aktion:'Antwort bei FragDenStaat'},
 {art:'Stelle',info:'Unternehmen',stellen_id:'bs10017',titel:'Deutsche Bahn AG',text:'Ein Beispiel für Betriebsvereinbarungen im Konzern statt Dienstvereinbarungen in einer Behörde.',url:v2+'12913',aktion:'Stelle ansehen'},
 {art:'Anfrage',info:'Volltext angefragt',titel:'Eingliederungsmanagement beim Landtag NRW',text:'Angefragt ist die geltende Dienstvereinbarung zum betrieblichen Eingliederungsmanagement.',url:fds+'dienstvereinbarung-zum-betrieblichen-eingliederungsmanagement/',aktion:'Vorgang bei FragDenStaat'}
]);
export const zeigeEntdecken=({q,filters,sort,page})=>!q.trim()&&!filters.length&&!sort&&page===1;
