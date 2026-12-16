import React, {useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {ShieldCheck} from 'lucide-react'
import './style.css'
const api = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/,'')
function App(){
  const [status,setStatus]=useState('Checking API…')
  async function check(){
    setStatus('Checking API…')
    try{
      const response=await fetch(api+'/api/v1/health',{signal:AbortSignal.timeout(15000)})
      const data=await response.json()
      if(!response.ok || data.status!=='ok' || data.service!=='STHIRA AI') throw Error()
      setStatus('API connected')
    }catch{setStatus('API unreachable. Check the server URL and allowed origin.')}
  }
  useEffect(()=>{check()},[])
  return <main className="min-h-screen grid place-items-center bg-radial from-slate-900 to-slate-950 text-white p-6">
    <section className="max-w-lg w-full rounded-3xl border border-cyan-200/20 bg-white/5 p-9 shadow-2xl">
      <ShieldCheck size={44} className="text-cyan-300"/>
      <h1 className="mt-6 text-4xl font-bold tracking-wide">STHIRA AI</h1>
      <p className="mt-2 text-slate-300">Know Before You Own.</p>
      <div className="my-7 border-t border-white/15 pt-6 text-xs tracking-widest text-cyan-200">ROUND 01 · CONNECTION TEST</div>
      <p role="status">{status}</p>
      <button onClick={check} className="mt-5 rounded-lg bg-cyan-200 text-slate-950 px-5 py-2 font-semibold cursor-pointer">Test again</button>
    </section>
  </main>
}
createRoot(document.getElementById('root')).render(<App/>)
