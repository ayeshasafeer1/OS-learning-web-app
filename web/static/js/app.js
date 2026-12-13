const $ = (id) => document.getElementById(id);
const views = ["overview","cpu","memory","deadlock","sync","quiz"];
function showView(name){
  views.forEach(v => $(v).classList.toggle("active", v===name));
  document.querySelectorAll(".nav-link").forEach(b=>b.classList.toggle("active",b.dataset.view===name));
  const labels={overview:"Overview",cpu:"CPU Scheduling",memory:"Memory Management",deadlock:"Deadlock & Banker’s",sync:"Process Synchronization",quiz:"Knowledge Check"};
  $("breadcrumb").textContent=labels[name];
  $("sidebar").classList.remove("open");
  window.scrollTo({top:0,behavior:"smooth"});
}
document.querySelectorAll(".nav-link").forEach(b=>b.addEventListener("click",()=>showView(b.dataset.view)));
document.querySelectorAll("[data-open]").forEach(c=>c.addEventListener("click",()=>showView(c.dataset.open)));
$("mobileMenu").addEventListener("click",()=>$("sidebar").classList.toggle("open"));
function toast(msg){const t=$("toast");t.textContent=msg;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2300)}
async function post(url,data){const r=await fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});const d=await r.json();if(!r.ok)throw new Error(d.error||"Something went wrong.");return d}
function showError(id,msg){$(id).textContent=msg;$(id).classList.remove("hidden")}
function clearError(id){$(id).classList.add("hidden")}

// CPU process input rows
let rowCounter=0;
function addProcess(pid="",at=0,bt=5,priority=1){
  rowCounter++;const row=document.createElement("div");row.className="process-row";
  row.innerHTML=`<input aria-label="Process ID" class="pid" value="${pid||"P"+rowCounter}"><input aria-label="Arrival time" class="at" type="number" min="0" value="${at}"><input aria-label="Burst time" class="bt" type="number" min="1" value="${bt}"><input aria-label="Priority" class="priority" type="number" min="1" value="${priority}"><button class="remove-row" title="Remove process">×</button>`;
  row.querySelector(".remove-row").addEventListener("click",()=>{if(document.querySelectorAll(".process-row").length>1)row.remove();else toast("At least one process is required.")});
  $("processRows").appendChild(row);
}
addProcess("P1",0,5,2);addProcess("P2",1,3,1);addProcess("P3",2,8,3);
$("addProcess").addEventListener("click",()=>addProcess("",0,4,1));
const cpuDescriptions={
 fcfs:["First Come First Served","Processes execute in the order they arrive. It is simple, but a long process can make shorter processes wait."],
 sjf:["Shortest Job First","Among the processes that have arrived, the process with the smallest CPU burst runs first. This version is non-preemptive."],
 srtf:["Shortest Remaining Time First","The CPU always runs the arrived process with the least remaining burst time. A new shorter job can preempt the current process."],
 rr:["Round Robin","Each ready process receives a fixed time quantum. If it is not finished, it returns to the end of the ready queue."],
 priority:["Priority Scheduling","The ready process with the highest priority runs first. In this simulator, a smaller priority number means higher priority."]
};
$("cpuAlgorithm").addEventListener("change",e=>{
 const a=e.target.value;$("quantumWrap").classList.toggle("hidden",a!=="rr");
 $("cpuConceptTitle").textContent=cpuDescriptions[a][0];$("cpuConcept").textContent=cpuDescriptions[a][1];
});
$("runCpu").addEventListener("click",async()=>{
 clearError("cpuError");const processes=[...document.querySelectorAll(".process-row")].map(r=>({pid:r.querySelector(".pid").value,at:r.querySelector(".at").value,bt:r.querySelector(".bt").value,priority:r.querySelector(".priority").value}));
 try{
  const d=await post("/api/cpu",{algorithm:$("cpuAlgorithm").value,quantum:$("quantum").value,processes});
  $("avgWt").textContent=d.avg_wt;$("avgTat").textContent=d.avg_tat;$("processCount").textContent=d.metrics.length;
  const total=d.gantt.reduce((s,x)=>s+x.end-x.start,0);
  $("ganttChart").innerHTML=d.gantt.map((x,i)=>`<div class="gantt-block ${x.pid==="Idle"?"idle":""}" style="--grow:${x.end-x.start};flex-basis:${Math.max(5,(x.end-x.start)/total*100)}%" title="${x.pid}: ${x.start}–${x.end}">${x.pid}</div>`).join("");
  const start=d.gantt[0]?.start??0,end=d.gantt[d.gantt.length-1]?.end??0;
  $("ganttTicks").innerHTML=`<span>${start}</span><span>${end} time units</span>`;
  $("cpuMetrics").innerHTML=d.metrics.map(x=>`<tr><td><b>${escapeHtml(x.pid)}</b></td><td>${x.at}</td><td>${x.bt}</td><td>${x.ct}</td><td>${x.tat}</td><td>${x.wt}</td></tr>`).join("");
  $("cpuSteps").innerHTML=d.gantt.map((x,i)=>`<div class="step-item"><div class="step-number">${i+1}</div><div><b>${escapeHtml(x.pid)} ${x.pid==="Idle"?"(CPU idle)": "executes"}</b><p>From time ${x.start} to ${x.end} · Duration: ${x.end-x.start} time units.</p></div></div>`).join("");
  $("cpuResults").classList.remove("hidden");$("cpuResults").scrollIntoView({behavior:"smooth",block:"start"});
 }catch(e){showError("cpuError",e.message)}
});

// Memory
const memDescriptions={
 FIFO:["First In First Out (FIFO)","FIFO replaces the page that entered memory first, regardless of how recently it was used."],
 LRU:["Least Recently Used (LRU)","LRU replaces the page that has not been used for the longest time in the past."],
 OPTIMAL:["Optimal Page Replacement","Optimal replaces the page whose next use is farthest in the future. It gives the minimum possible faults when the future reference string is known."]
};
$("memAlgorithm").addEventListener("change",e=>{const d=memDescriptions[e.target.value];$("memConceptTitle").textContent=d[0];$("memConcept").textContent=d[1]});
$("runMemory").addEventListener("click",async()=>{
 clearError("memoryError");
 try{
  const d=await post("/api/memory",{algorithm:$("memAlgorithm").value,references:$("references").value,frames:$("frameCount").value});
  $("pageFaults").textContent=d.faults;$("pageHits").textContent=d.hits;$("hitRatio").textContent=d.hit_ratio+"%";
  const frameCount=Number($("frameCount").value);
  let head="<thead><tr><th>Frame / Ref</th>"+d.trace.map(x=>`<th>${x.page}</th>`).join("")+"</tr></thead><tbody>";
  for(let f=0;f<frameCount;f++)head+=`<tr><th>Frame ${f+1}</th>`+d.trace.map(x=>`<td>${x.frames[f]===undefined?"—":x.frames[f]}</td>`).join("")+"</tr>";
  head+="<tr><th>Status</th>"+d.trace.map(x=>`<td class="${x.hit?"hit-cell":"fault-cell"}">${x.hit?"Hit":"Fault"}</td>`).join("")+"</tr></tbody>";
  $("memoryTable").innerHTML=head;
  $("memoryExplanation").innerHTML=d.trace.map((x,i)=>`<div class="step-item"><div class="step-number">${i+1}</div><div><b>Reference ${x.page}: ${x.hit?"Page hit":"Page fault"}</b><p>${x.hit?"The page is already loaded in memory.":(x.replaced===null?"A free frame is used.":`Page ${x.replaced} is replaced by page ${x.page}.`)} Frames: [${x.frames.join(", ")}]</p></div></div>`).join("");
  $("memoryResults").classList.remove("hidden");$("memoryResults").scrollIntoView({behavior:"smooth",block:"start"});
 }catch(e){showError("memoryError",e.message)}
});

// Banker
function parseMatrix(text){return text.trim().split(/\n+/).map(line=>line.split(",").map(x=>{const n=Number(x.trim());if(!Number.isInteger(n))throw new Error("Matrix values must be whole numbers separated by commas.");return n}))}
$("runBanker").addEventListener("click",async()=>{
 clearError("bankerError");
 try{
  const d=await post("/api/banker",{allocation:parseMatrix($("allocation").value),maximum:parseMatrix($("maximum").value),available:$("available").value.split(",").map(x=>{const n=Number(x.trim());if(!Number.isInteger(n))throw new Error("Available values must be whole numbers.");return n})});
  $("bankerStatus").textContent=d.safe?"✓ Safe state":"! Unsafe state";
  $("safeBanner").className="safe-banner"+(d.safe?"":" unsafe");$("safeBanner").textContent=d.message+(d.safe?" Safe sequence: "+d.sequence.join(" → "):" No complete safe sequence was found.");
  $("needTable").innerHTML="<thead><tr><th>Process</th>"+d.need[0].map((_,i)=>`<th>Resource ${i+1}</th>`).join("")+"</tr></thead><tbody>"+d.need.map((r,i)=>`<tr><td>P${i}</td>${r.map(v=>`<td>${v}</td>`).join("")}</tr>`).join("")+"</tbody>";
  $("bankerSteps").innerHTML=d.steps.length?d.steps.map((s,i)=>`<div class="step-item"><div class="step-number">${i+1}</div><div><b>${s.process} can complete</b><p>Need [${s.need.join(", ")}] is within available Work [${s.work_before.join(", ")}]. After completion, Work becomes [${s.work_after.join(", ")}].</p></div></div>`).join(""):"<div class='step-item'><div><b>No process can safely proceed.</b><p>Try changing the available resources or maximum demands.</p></div></div>";
  $("bankerResults").classList.remove("hidden");$("bankerResults").scrollIntoView({behavior:"smooth",block:"start"});
 }catch(e){showError("bankerError",e.message)}
});

function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}

// Quiz
let quizQuestions=[];
async function loadQuiz(){
 const r=await fetch("/api/quiz");quizQuestions=await r.json();
 $("quizQuestions").innerHTML=quizQuestions.map((q,i)=>`<div class="question"><h3><span class="question-number">Q${i+1}.</span>${escapeHtml(q.q)}</h3>${q.options.map((o,j)=>`<label class="option"><input type="radio" name="q${i}" value="${j}"><span>${escapeHtml(o)}</span></label>`).join("")}</div>`).join("");
 document.querySelectorAll("#quizQuestions input").forEach(x=>x.addEventListener("change",updateQuizProgress));
 $("quizResults").classList.add("hidden");updateQuizProgress();
}
function updateQuizProgress(){const count=quizQuestions.filter((q,i)=>document.querySelector(`input[name="q${i}"]:checked`)).length;$("quizProgress").textContent=count+"/"+quizQuestions.length}
$("quizForm").addEventListener("submit",async e=>{
 e.preventDefault();const answers=quizQuestions.map((q,i)=>{const el=document.querySelector(`input[name="q${i}"]:checked`);return el?Number(el.value):null});
 if(answers.some(x=>x===null)){toast("Please answer all questions first.");return}
 try{const d=await post("/api/quiz",{answers});$("quizResults").innerHTML=`<strong>Your score: ${d.score}/${d.total}</strong><br>`+d.details.map((x,i)=>`<p>Q${i+1}: ${x.correct?"Correct ✓":"Incorrect ✕"} — ${escapeHtml(x.why)}</p>`).join("");$("quizResults").classList.remove("hidden");$("quizResults").scrollIntoView({behavior:"smooth",block:"center"})}catch(err){toast(err.message)}
});
loadQuiz();


// Process synchronization playground
let mutexOwner = null;
function renderMutex(message){
 const visual=$("mutexVisual");
 visual.classList.toggle("locked",!!mutexOwner);
 visual.innerHTML=`<span class="lock-icon">${mutexOwner?"🔒":"🔓"}</span><b>${mutexOwner?"Lock owned by "+mutexOwner:"Lock is available"}</b><small>${mutexOwner?"Other processes must wait until the lock is released.":"No process currently owns the resource."}</small>`;
 $("mutexFeedback").textContent=message;
}
function acquireMutex(pid){if(!mutexOwner){mutexOwner=pid;renderMutex(pid+" acquired the lock and entered the critical section.")}else if(mutexOwner===pid){renderMutex(pid+" already owns the lock.")}else{renderMutex(pid+" must wait. "+mutexOwner+" currently owns the lock.")}}
$("mutexP1").addEventListener("click",()=>acquireMutex("P1"));
$("mutexP2").addEventListener("click",()=>acquireMutex("P2"));
$("mutexRelease").addEventListener("click",()=>{if(!mutexOwner){renderMutex("The lock is already free.");return}const old=mutexOwner;mutexOwner=null;renderMutex(old+" released the lock. Another process may now acquire it.")});
let semaphore=2;
function renderSemaphore(msg){$("semValue").textContent=semaphore;$("semFeedback").textContent=msg}
$("semWait").addEventListener("click",()=>{if(semaphore===0){renderSemaphore("No permit is available. The process would block until another process calls signal().");return}semaphore--;renderSemaphore("wait() succeeded. One permit was taken; available permits: "+semaphore+".")});
$("semSignal").addEventListener("click",()=>{if(semaphore===5){renderSemaphore("Demo limit reached (5). No more permits can be added.");return}semaphore++;renderSemaphore("signal() released a permit. Available permits: "+semaphore+".")});
let buffer=[];
function renderBuffer(msg){$("bufferSlots").innerHTML=Array.from({length:4},(_,i)=>`<span class="${buffer[i]!==undefined?"filled":""}">${buffer[i]??"Empty"}</span>`).join("");$("bufferCount").textContent=buffer.length+" / 4";$("bufferFeedback").textContent=msg}
$("produceItem").addEventListener("click",()=>{if(buffer.length===4){renderBuffer("Buffer is full. Producer must wait until the consumer removes an item.");return}const item="Item "+(buffer.length?Number(buffer[buffer.length-1].split(" ")[1])+1:1);buffer.push(item);renderBuffer("Producer inserted "+item+" into the buffer.")});
$("consumeItem").addEventListener("click",()=>{if(!buffer.length){renderBuffer("Buffer is empty. Consumer must wait until the producer adds an item.");return}const item=buffer.shift();renderBuffer("Consumer removed "+item+" from the buffer.")});
let readers=0,writer=false;
function renderRW(msg){$("rwStatus").innerHTML=writer?"<span class='rw-indicator writing'></span> Writer is writing (exclusive access)":readers?`<span class='rw-indicator reading'></span> ${readers} reader${readers===1?"":"s"} reading` :"<span class='status-dot'></span> Resource is idle";$("rwFeedback").textContent=msg}
$("startReader").addEventListener("click",()=>{if(writer){renderRW("Reader must wait because a writer currently has exclusive access.");return}readers++;renderRW("A reader started. Multiple readers can access the data together. Active readers: "+readers+".")});
$("startWriter").addEventListener("click",()=>{if(writer||readers){renderRW("Writer must wait until all readers finish and no other writer is active.");return}writer=true;renderRW("Writer acquired exclusive access. No reader or other writer can enter now.")});
$("endRW").addEventListener("click",()=>{if(writer)writer=false;else if(readers)readers--;else{renderRW("There is no active reader or writer to finish.");return}renderRW("One activity finished. Current readers: "+readers+".")});
let philTurn=0,philEating=-1;
function renderPhilosophers(msg){document.querySelectorAll("#philosophers button").forEach((b,i)=>{b.classList.toggle("eating",i===philEating);b.querySelector("small").textContent=i===philEating?"Eating":"Thinking"});$("philFeedback").textContent=msg}
$("philStep").addEventListener("click",()=>{const candidate=philTurn%5,left=(candidate+4)%5,right=(candidate+1)%5;if(philEating===left||philEating===right){renderPhilosophers("P"+(candidate+1)+" cannot eat because a neighbouring philosopher is using a shared fork. Try again.");philTurn++;return}philEating=candidate;renderPhilosophers("P"+(candidate+1)+" picked up both forks and is eating. Its neighbours must wait.");philTurn++});
$("philReset").addEventListener("click",()=>{philTurn=0;philEating=-1;renderPhilosophers("All philosophers are thinking. Start the simulation again.")});
