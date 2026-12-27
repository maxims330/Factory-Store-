import {stat} from "node:fs/promises";
import {createReadStream} from "node:fs";
import {join} from "node:path";
import {Readable} from "node:stream";
export const dynamic = "force-dynamic";
export const runtime = "nodejs";
const types:Record<string,string>={"film.mp4":"video/mp4","cover.jpg":"image/jpeg",
  "captions.srt":"application/x-subrip","post.txt":"text/plain; charset=utf-8","qc.json":"application/json"};
export async function GET(req:Request){
  const search=new URL(req.url).searchParams;
  const id=search.get("id")||"",file=search.get("file")||"film.mp4";
  if(!/^[a-z][a-z0-9-]{1,39}$/.test(id)||!Object.hasOwn(types,file))return new Response(null,{status:404});
  const local=join(process.env.STORY_HOME||join(process.cwd(),".story-factory"),"exports",id,file);
  const cinematic=join(process.cwd(),"assets","editions",id,file);
  try{
    let path=local;
    try { await stat(local); } catch { path=cinematic; }
    const {size}=await stat(path);
    let start=0,end=size-1;
    const range=req.headers.get("range");
    if(range){
      const m=/^bytes=(\d*)-(\d*)$/.exec(range);
      if(!m||(!m[1]&&!m[2]))return new Response(null,{status:416});
      if(!m[1])start=Math.max(0,size-Number(m[2]));
      else {start=Number(m[1]);if(m[2])end=Math.min(end,Number(m[2]))}
      if(start> end ||start>=size)return new Response(null,{status:416,headers:{"Content-Range":"bytes */"+size}});
    }
    const headers=new Headers({"Accept-Ranges":"bytes","Content-Type":types[file],
      "Content-Length":String(end-start+1),"X-Content-Type-Options":"nosniff","Cache-Control":"private, max-age=60"});
    if(range)headers.set("Content-Range","bytes "+start+"-"+end+"/"+size);
    if(search.has("download"))headers.set("Content-Disposition",'attachment; filename="'+id+"-"+file+'"');
    return new Response(Readable.toWeb(createReadStream(path,{start,end})) as ReadableStream,{status:range?206:200,headers});
  }catch{return new Response(null,{status:404})}
}
