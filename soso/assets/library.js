const ids=['event','source','type','kind','status','year','division'];
const inputs=ids.map(id=>document.getElementById(id)).filter(Boolean);
const query=document.getElementById('query');
const count=document.getElementById('count');
const rows=Array.from(document.querySelectorAll('tbody tr'), row=>({row,text:sosoSearch.normalize(row.textContent)}));
const sorter=new Intl.Collator(undefined,{numeric:true,sensitivity:'base'});
const sortButtons=Array.from(document.querySelectorAll('button[data-sort]'));
let sortedBy='name', ascending=true;
for(const button of sortButtons)button.addEventListener('click',()=>{
 const name=button.dataset.sort;
 ascending=(name!==sortedBy || !ascending);
 sortedBy=name;
 for(const b of sortButtons)b.parentElement.removeAttribute('aria-sort');
 button.parentElement.setAttribute('aria-sort',ascending?'ascending':'descending');
 const weight=ascending?1:-1;
 rows.sort((a,b)=>{
  const av=a.row.dataset[name],bv=b.row.dataset[name];
  return weight*(sorter.compare(av,bv)||(name==='kind'?sorter.compare(a.row.dataset.type,b.row.dataset.type):0))
    || sorter.compare(a.row.dataset.name,b.row.dataset.name);
 });
 const tbody=document.querySelector('tbody');
 for(const {row} of rows)tbody.appendChild(row);
});
function filter(){
 const terms=sosoSearch.normalize(query.value).trim().split(/\s+/).filter(Boolean);
 let shown=0;
 for(const {row,text} of rows){
  const match=terms.every(term=>text.includes(term)) && inputs.every(input=>
   !input.value || row.dataset[input.id].split('|').includes(input.value));
  row.hidden=!match;
  if(match)shown++;
 }
 count.textContent=shown.toLocaleString()+' of '+rows.length.toLocaleString()+' entries';
}
const filterFields=[[query,'q'],...inputs.map(input=>[input,input.id])];
function restoreFilters(){
 const params=new URLSearchParams(location.hash.slice(1)||location.search);
 for(const [input,key] of filterFields)input.value=params.get(key)||'';
 filter();
}
function updateFilters(){
 const params=new URLSearchParams();
 for(const [input,key] of filterFields)if(input.value)params.set(key,input.value);
 const hash=params.size?'#'+params.toString():'';
 sosoSearch.remember(hash,true);
 filter();
}
for(const [input] of filterFields)input.addEventListener('input',updateFilters);
window.addEventListener('hashchange',restoreFilters);
window.addEventListener('pageshow',restoreFilters);
document.getElementById('reset').addEventListener('click',()=>{
 for(const [input] of filterFields)input.value='';
 updateFilters();
 query.focus();
});
restoreFilters();
