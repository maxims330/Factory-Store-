import {execFile, spawn} from "node:child_process";
import {promisify} from "node:util";
import {join} from "node:path";
import {closeSync, mkdirSync, openSync} from "node:fs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";
const data = process.env.STORY_HOME || join(process.cwd(), ".story-factory");
const reply=(body:unknown,status=200)=>Response.json(body,{status,headers:{"Cache-Control":"no-store"}});
const script=join(process.cwd(),"engine","factory.py");
async function run(action:string) {
  const {stdout}=await promisify(execFile)("python3",[script,action],{timeout:15000,maxBuffer:4*1024*1024});
  return JSON.parse(stdout);
}
export async function GET(){
  try{return reply(await run("status"))}
  catch{return reply({error:"Nie udało się odczytać kolejki. Sprawdź instalację silnika."},503)}
}
export async function POST(req: Request) {
  const origin=req.headers.get("origin");
  if (!origin || req.headers.get("x-story-factory")!=="1" ||
      ![req.headers.get("host"),req.headers.get("x-forwarded-host")].includes(new URL(origin).host) ||
      !req.headers.get("content-type")?.startsWith("application/json"))return reply({},403);
  const input=await req.json().catch(()=>null);
  const action=input?.action;
  if (typeof action!=="string"||!["plan","resume","retry","pause"].includes(action))return reply({},400);
  try{
    const state=await run(action);
    if (!state.paused && !state.worker && state.jobs.some((j:{state:string,language?:string})=>j.language==="pl"&&["queued","rendering"].includes(j.state))){
      mkdirSync(data,{recursive:true});
      const fd=openSync(join(data,"render.log"),"a",0o600);
      try {
        const child=spawn("python3",[script,"work"],{stdio:["ignore","ignore",fd],detached:true});
        child.on("error",()=>console.warn("Nie udało się uruchomić silnika."));
        child.unref();
      }finally{closeSync(fd)}
    }
    return reply(state);
  }catch{return reply({error:"Nie udało się uruchomić kolejki."},503)}
}

