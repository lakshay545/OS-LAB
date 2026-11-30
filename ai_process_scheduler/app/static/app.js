const rows = document.getElementById("processRows");
let processCount = 0;
function addProcess(p = {}) {
  processCount++;
  const tr = document.createElement("tr");
  tr.innerHTML = `<td><input aria-label="Process ID" class="pid" value="${p.pid || `P${processCount}`}"></td>
    <td><input aria-label="Arrival time" class="arrival" type="number" min="0" value="${p.arrival_time ?? 0}"></td>
    <td><input aria-label="Burst time" class="burst" type="number" min="1" value="${p.burst_time ?? 5}"></td>
    <td><input aria-label="Priority" class="priority" type="number" min="0" value="${p.priority ?? 1}"></td>
    <td><button class="danger" aria-label="Remove process" title="Remove">✕</button></td>`;
  tr.querySelector("button").addEventListener("click", () => tr.remove());
  rows.appendChild(tr);
}
function loadSample() {
  rows.innerHTML = ""; processCount = 0;
  [{pid:"P1",arrival_time:0,burst_time:7,priority:2},{pid:"P2",arrival_time:2,burst_time:4,priority:1},
   {pid:"P3",arrival_time:3,burst_time:1,priority:3},{pid:"P4",arrival_time:5,burst_time:4,priority:2}].forEach(addProcess);
}
function getProcesses() {
  return [...rows.querySelectorAll("tr")].map(tr => ({
    pid:tr.querySelector(".pid").value.trim(),
    arrival_time:Number(tr.querySelector(".arrival").value),
    burst_time:Number(tr.querySelector(".burst").value),
    priority:Number(tr.querySelector(".priority").value)
  }));
}
function metric(label,value){return `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`}
function render(data) {
  const rec = document.getElementById("recommendation");
  rec.classList.remove("hidden");
  rec.innerHTML = `<div class="rec-label">AI workload recommendation</div><div class="rec-name">${data.recommendation.algorithm}</div>
    <div class="rec-method">${data.recommendation.method}${data.recommendation.note ? " · "+data.recommendation.note : ""}</div>`;
  const results = document.getElementById("results"); results.classList.remove("hidden");
  const cards = document.getElementById("cards"); cards.innerHTML = "";
  const details = document.getElementById("details"); details.innerHTML = "";
  for (const [name,result] of Object.entries(data.results)) {
    const a = result.averages;
    const card = document.createElement("article"); card.className = "metric-card";
    card.innerHTML = `<h3>${name}</h3>${metric("Avg. waiting",a.waiting_time+" ms")}${metric("Avg. turnaround",a.turnaround_time+" ms")}${metric("Avg. response",a.response_time+" ms")}${metric("CPU utilization",result.cpu_utilization+"%")}${metric("Throughput",result.throughput+" jobs/unit")}`;
    cards.appendChild(card);
    const section = document.createElement("article"); section.className = "algo";
    const maxTime = Math.max(...result.gantt.map(s=>s.end),1);
    const blocks = result.gantt.map(s=>`<div class="slot" style="flex:${s.end-s.start}"><b>${s.pid}</b><small>${s.start}–${s.end}</small></div>`).join("");
    const processRows = result.processes.map(p=>`<tr><td>${p.pid}</td><td>${p.completion_time}</td><td>${p.turnaround_time}</td><td>${p.waiting_time}</td><td>${p.response_time}</td></tr>`).join("");
    section.innerHTML = `<h3>${name} · Gantt chart</h3><div class="gantt">${blocks}</div>
      <div class="timeline"><span>0</span><span>${maxTime} time units</span></div>
      <div class="table-wrap"><table class="process-table"><thead><tr><th>Process</th><th>Completion</th><th>Turnaround</th><th>Waiting</th><th>Response</th></tr></thead><tbody>${processRows}</tbody></table></div>`;
    details.appendChild(section);
  }
}
document.getElementById("addBtn").addEventListener("click",()=>addProcess());
document.getElementById("sampleBtn").addEventListener("click",loadSample);
document.getElementById("runBtn").addEventListener("click",async()=>{
  const button=document.getElementById("runBtn"), error=document.getElementById("error");
  error.textContent="";
  try{
    const payload={processes:getProcesses(),quantum:Number(document.getElementById("quantum").value)};
    button.disabled=true;button.textContent="Running…";
    const response=await fetch("/api/simulate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const data=await response.json();
    if(!response.ok) throw new Error(data.detail || "Simulation failed.");
    render(data);
  }catch(e){error.textContent=e.message;}
  finally{button.disabled=false;button.textContent="Run simulation →";}
});
loadSample();
