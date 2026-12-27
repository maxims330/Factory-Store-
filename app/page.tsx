"use client";
import {useEffect,useState} from "react";
type Job={day?:string|null;language?:string;id:string;title:string;caption:string;state:string;voice:string;seconds:number;issue:string|null;tries:number;
  cinematic?:boolean; revision?:number; qc?:{width:number;height:number;fps:number;bytes:number;peak_dB:number;wide_shots?:number;dissolves?:number;distinct_source_frames?:number;notes?:string}};
type Batch={jobs:Job[];limit:number;worker:boolean;paused:boolean;today:string;addedToday:number;productionMode?:"legacy"|"native3d";nativeStatus?:string};
const names:Record<string,string>={ready:"Gotowy",draft:"Szkic",failed:"Błąd",queued:"W kolejce",rendering:"Renderowanie",idea:"Scenariusz",missing:"Brak pliku",needs_voice:"Brak polskiego lektora"};
const file=(j:Job,name="film.mp4",save=false)=>"/api/media?id="+j.id+"&file="+name+(save?"&download=1":"");
const done=(j:Job)=>["ready","draft"].includes(j.state);
const time=(s:number)=>Math.floor(Math.round(s)/60)+":"+String(Math.round(s)%60).padStart(2,"0");
export default function Studio(){
 const [batch,setBatch]=useState<Batch|null>(null);
 const [active,setActive]=useState("");
 const [archive,setArchive]=useState(false);
 const [error,setError]=useState("");
 const [busy,setBusy]=useState("");
 const [filter,setFilter]=useState("all");
 const [notice,setNotice]=useState("");
 async function refresh(action?:string){
  if(action)setBusy(action);
  try{
   const response=await fetch("/api/jobs",action?{method:"POST",headers:{"Content-Type":"application/json","X-Story-Factory":"1"},body:JSON.stringify({action})}:{cache:"no-store"});
   if(!response.ok)throw Error();
   const data=await response.json();
   if(!Array.isArray(data.jobs))throw Error();
   setBatch(data);setError("");
  }catch{setError("Nie udało się połączyć z kolejką. Spróbuj odświeżyć widok.")}
  finally{if(action)setBusy("")}
 }
 useEffect(()=>{refresh();const id=setInterval(()=>{if(!document.hidden)refresh()},8000);return()=>clearInterval(id)},[]);
 const all=batch?.jobs??[];
 const native=batch?.productionMode==="native3d";
 const jobs=all.filter(j=>archive?j.language!=="pl":j.language==="pl").slice().sort((a,b)=>(b.revision??0)-(a.revision??0)||(b.day??"").localeCompare(a.day??""));
 const selected=jobs.find(j=>j.id===active)??jobs[0];
 const ready=jobs.filter(j=>j.state==="ready").length,drafts=jobs.filter(j=>j.state==="draft").length;
 const waiting=jobs.filter(j=>["queued","rendering"].includes(j.state)).length;
 const failed=jobs.filter(j=>j.state==="failed" && j.tries<3).length;
 const left=Math.max(0,Math.min(jobs.filter(j=>j.state==="idea"&&j.language==="pl").length,(batch?.limit??0)-(batch?.addedToday??0)));
 const action=batch?.paused?"resume":batch?.worker?"pause":waiting?"resume":failed?"retry":"plan";
 const buttons:Record<string,string>={pause:"Wstrzymaj po filmie",resume:"Wznów produkcję",retry:"Ponów nieudane",plan:left?"Wyprodukuj "+left:"Brak nowych zleceń"};
 async function copyPost(j:Job){
  try{await navigator.clipboard.writeText(j.title+"\n\n"+j.caption+"\n\nAutorska animacja. Narracja i produkcja ze wsparciem AI.");setNotice("Skopiowano opis")}
  catch{setNotice("Użyj linku do pliku TXT")}
  setTimeout(()=>setNotice(""),2300)
 }
 return <main>
  <header><div className="brand"><i aria-hidden>▶</i> STORY FACTORY <b>AI</b></div><div className="live"><em className={batch?.worker?"on":""}/>{!batch?"Łączenie":batch.paused?"Wstrzymano":batch.worker?"Produkcja w toku":"Studio • lokalne"}</div></header>
  <section className="title"><div><small>SERIA 01　 /　 NOCNA LINIA</small><h1>Studio produkcji</h1></div>
    <button className="primary" disabled={!batch||!!busy||archive||native||(action==="plan"&&!left)} onClick={()=>refresh(action)}>{native?"Animacja 3D – testy":busy?"Zapisuję…":buttons[action]}</button></section>
  {native&&<aside role="status">Nowy tryb: natywna animacja 3D. Test renderu CPU zaliczony (30 różnych klatek, 30 kl./s). Dopracowanie modeli, lokacji i ruchów postaci w toku. Dawne filmy są zachowane jako szkice, a ich masowa produkcja jest wyłączona.</aside>}
  {error&&<aside role="alert">{error} <button onClick={()=>refresh()}>Odśwież</button></aside>}
  <nav className="actions" style={{marginBottom:15}}>{["Polskie filmy","Archiwum angielskie"].map((name,i)=><button key={name} aria-pressed={archive===!!i} className={archive===!!i?"primary":""} onClick={()=>{setArchive(!!i);setActive("");setFilter("all");setNotice("")}}>{name} ({all.filter(j=>i?j.language!=="pl":j.language==="pl").length})</button>)}</nav>
  {batch&&!jobs.length&&<p>Brak filmów w tej wersji językowej.</p>}
  <section className="numbers">
   <div><small>Gotowe do oceny</small><strong className="mint">{ready}</strong></div>
   <div><small>Szkice</small><strong>{drafts}</strong></div>
   <div><small>W produkcji</small><strong>{waiting}</strong></div>
   <div><small>Dziś łącznie</small><strong>{batch?.addedToday??0}<sup> / {batch?.limit??10}</sup></strong></div>
  </section>
  {selected&&<section className="grid">
   <article><div className="viewer">{done(selected)?
    <video key={selected.id} playsInline controls preload="metadata" poster={file(selected,"cover.jpg")} src={file(selected)} aria-label={selected.title}/>:
    <div className="placeholder"><span>{names[selected.state]}</span><b>{selected.title}</b><p>{selected.issue||"Podgląd pojawi się po kontroli technicznej."}</p></div>}
    </div><div className="detail"><div className="row"><small>{selected.language==="pl"?"PL":"EN"}　 /　 9∶16　 /　 {time(selected.seconds)}</small><span className={selected.state}>{names[selected.state]}</span></div>
     <h2>{selected.title}</h2><p>{selected.caption}</p>
     {selected.qc&&<div className="tech">{selected.qc.width} × {selected.qc.height}　 {selected.qc.fps} kl./s　 {(selected.qc.bytes/1000000).toFixed(1)} MB<br/>✓ Techniczna kontrola pliku. Wymagana ocena stylu, wymowy i zgodności napisów.{selected.cinematic&&<><br/>Montaż filmowy V{selected.revision} • {selected.qc.wide_shots} szerszych planów • {selected.qc.dissolves} płynnych przejść.<br/>Klipy źródłowe skalowane i retimowane do 30 kl./s.</>}</div>}
     {selected.voice==="preview"&&<p className="note">Szkic ma głos roboczy. Sprawdź sceny i podmień nagranie przed publikacją.</p>}
     {done(selected)&&<><div className="actions"><a className="primary" href={file(selected,"film.mp4",true)}>Pobierz MP4 ↓</a><button onClick={()=>copyPost(selected)}>Kopiuj opis</button></div>
     <div className="links"><a href={file(selected,"captions.srt",true)}>Napisy SRT</a><a href={file(selected,"post.txt",true)}>Opis TXT</a><a href={file(selected,"qc.json",true)}>Raport JSON</a></div>
     {notice&&<p role="status">{notice}</p>}</>}
     <footer>Eksport plików • Publikacja wyłączona<br/>YouTube i TikTok są niepołączone.</footer>
    </div></article>
   <section className="queue"><div className="row"><h3>{archive?"Archiwum":"Odcinki"}</h3><select value={filter} onChange={e=>setFilter(e.target.value)} aria-label="Filtr stanu">
      <option value="all">Wszystkie ({jobs.length})</option>{Object.entries(names).filter(([id])=>jobs.some(j=>j.state===id)).map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></div>
    <div className="list">{jobs.map((j,idx)=>filter!=="all"&&filter!==j.state?null:<button key={j.id} className={"item"+(selected.id===j.id?" chosen":"")} onClick={()=>{setActive(j.id);setNotice("");if(window.innerWidth<900)document.querySelector("article")?.scrollIntoView({behavior:"smooth"})}}>
      {done(j)?<img alt="" src={file(j,"cover.jpg")}/>:<i>{String(idx+1).padStart(2,"0")}</i>}
      <div><b>{j.title}</b><small>{j.cinematic?`V${j.revision} · `:""}{time(j.seconds)}　·　{j.voice==="master"?(j.language==="pl"?"Polski lektor":"Angielski lektor"):"Głos roboczy"}</small></div><span className={j.state}>{names[j.state]}</span>
    </button>)}</div>
   </section>
  </section>}
  <div className="bottom">Dzień produkcyjny {batch?.today}　•　Europe/Warsaw　•　Tryb próbny: 1 odcinek przed skalowaniem do 10 dziennie</div>
 </main>
}

