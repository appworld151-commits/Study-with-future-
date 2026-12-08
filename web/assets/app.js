const $ = (id) => document.getElementById(id);
const formatSize = (bytes) => bytes < 1024*1024 ? (bytes/1024).toFixed(0)+" KB" : (bytes/1024/1024).toFixed(1)+" MB";
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function showView(view){
  document.querySelectorAll(".view").forEach(section=>section.classList.toggle("active",section.id==="view-"+view));
  document.querySelectorAll(".nav-item").forEach(button=>button.classList.toggle("active",button.dataset.view===view));
  if(view==="books") loadBooks();
}
document.querySelectorAll("[data-go], [data-view]").forEach(el=>el.addEventListener("click",()=>showView(el.dataset.go||el.dataset.view)));
async function loadServer(){
  try{const r=await fetch("/api/health");if(!r.ok)throw new Error();const d=await r.json();$("server-status").textContent="● سێرڤەر پەیوەستە";$("server-status").title=d.gemini_configured?"Gemini ئامادەیە":"GEMINI_API_KEY دانەنراوە";}
  catch{$("server-status").textContent="● پەیوەندی بەردەست نییە";}
}
async function loadBooks(){
  try{
    const r=await fetch("/api/books");if(!r.ok)throw new Error();const data=await r.json();
    $("book-count").textContent=data.count+" کتێب";
    $("book-list").innerHTML=data.items.length?data.items.map(book=>'<a class="book-row" href="'+escapeHtml(book.url)+'" target="_blank" rel="noopener"><div><b>'+escapeHtml(book.title)+'</b><small>'+escapeHtml(book.grade)+' · '+escapeHtml(book.subject)+' · '+formatSize(book.size_bytes)+'</small></div><span class="book-tag">کردنەوەی PDF ←</span></a>').join(""):'<div class="loading">هێشتا کتێبێک لە کتێبخانە بارنەکراوە. PDF ـەکان لە فۆڵدەری textbooks دابنێ.</div>';
  }catch{$("book-list").innerHTML='<div class="loading">نەتوانرا کتێبەکان باربکرێن. تکایە پەیوەندی سێرڤەر بپشکنە.</div>';}
}
$("tutor-form").addEventListener("submit",async event=>{
  event.preventDefault();
  const question=$("tutor-question").value.trim();if(!question)return;
  const messages=$("chat-messages"), submit=$("tutor-submit");
  messages.insertAdjacentHTML("beforeend",'<div class="chat-bubble user">'+escapeHtml(question)+'</div>');
  $("tutor-question").value="";submit.disabled=true;submit.textContent="چاوەڕێ بکە...";
  const pending=document.createElement("div");pending.className="chat-bubble assistant";pending.textContent="⏳ وەڵام ئامادە دەکرێت...";messages.appendChild(pending);messages.scrollTop=messages.scrollHeight;
  try{
    const r=await fetch("/api/tutor",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question,language:"Sorani Kurdish"})});
    const data=await r.json();if(!r.ok)throw new Error(data.detail||"کێشەیەک ڕوویدا");
    pending.textContent=data.answer||"وەڵامێک بەردەست نەبوو.";
  }catch(error){pending.textContent="ببورە، نەتوانرا وەڵام وەربگیرێت: "+error.message;}
  finally{submit.disabled=false;submit.textContent="ناردنی پرسیار ←";messages.scrollTop=messages.scrollHeight;}
});
if("serviceWorker" in navigator)window.addEventListener("load",()=>navigator.serviceWorker.register("/sw.js").catch(()=>{}));
loadServer();loadBooks();
