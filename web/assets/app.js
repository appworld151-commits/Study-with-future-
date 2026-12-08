const $ = (id) => document.getElementById(id);
const formatSize = (bytes) => bytes < 1024*1024 ? (bytes/1024).toFixed(0)+" KB" : (bytes/1024/1024).toFixed(1)+" MB";
async function loadServer(){
  try{
    const response=await fetch("/api/health");
    if(!response.ok) throw new Error("Server unavailable");
    $("server-status").textContent="● سێرڤەر پەیوەستە";
  }catch(e){$("server-status").textContent="● پەیوەندی بەردەست نییە";}
}
async function loadBooks(){
  try{
    const response=await fetch("/api/books");
    if(!response.ok) throw new Error("Could not load books");
    const data=await response.json();
    $("book-count").textContent=data.count+" کتێب";
    const list=$("book-list");
    if(!data.items.length){list.innerHTML='<div class="loading">هێشتا کتێبێک لە کتێبخانە بارنەکراوە.</div>';return;}
    list.innerHTML=data.items.map(book=>'<div class="book-row"><div><b>'+escapeHtml(book.title)+'</b><small>'+escapeHtml(book.grade)+' · '+escapeHtml(book.subject)+' · '+formatSize(book.size_bytes)+'</small></div><span class="book-tag">PDF</span></div>').join("");
  }catch(e){$("book-list").innerHTML='<div class="loading">نەتوانرا کتێبەکان باربکرێن.</div>';}
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
document.querySelectorAll("[data-go], [data-view]").forEach(el=>el.addEventListener("click",()=>{
  const view=el.dataset.go||el.dataset.view;
  if(view==="books") $("content-panel").scrollIntoView({behavior:"smooth"});
  else if(view!=="home") alert("ئەم بەشە لە قۆناغی داهاتوودا چالاک دەکرێت.");
  document.querySelectorAll(".nav-item").forEach(n=>n.classList.toggle("active",n.dataset.view===view));
}));
if("serviceWorker" in navigator){window.addEventListener("load",()=>navigator.serviceWorker.register("/sw.js").catch(()=>{}));}
loadServer();loadBooks();
