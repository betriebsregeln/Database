const idPattern=/^(?:br|r)([1-9][0-9]*)$/i;
const rulePath=/^(Vereinbarungen|Weisungen)\/((?:br|r)[1-9][0-9]*)\/dokument\.md$/;
const legacyGroupPath=/^Gruppenregeln\/(gr[1-9][0-9]*)\/dokument\.md$/;
const repository='https://github.com/betriebsregeln/Database';

export function ruleNumber(value){
 return typeof value==='string'?idPattern.exec(value)?.[1]??null:null;
}

export function ruleNumberFromURL(value){
 const u=new URL(value);
 return u.pathname.match(/\/(?:br|r)([1-9][0-9]{0,8})\/?$/)?.[1]??ruleNumber(u.searchParams.get('id'));
}

export function ruleGithubUrl(record,revision){
 const match=typeof record?.pfad==='string'&&rulePath.exec(record.pfad);
 const legacy=typeof record?.pfad==='string'&&legacyGroupPath.exec(record.pfad);
 if((match?.[2]??legacy?.[1])!==record?.dokument_id||!record?.dokument_id)return null;
 const ref=typeof revision==='string'&&/^[0-9a-f]{40}$/.test(revision)?revision:'main';
 return repository+'/blob/'+ref+'/'+record.pfad;
}

export function rulePageUrl(record){
 const number=ruleNumber(record?.dokument_id);
 return number&&ruleGithubUrl(record)&&number.length<=9?'./r'+number:null;
}
