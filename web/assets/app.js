"use strict";
/* Study with Future web app. No inline scripts (CSP); all text is inserted with textContent. */

const I18N = {
  ckb: {
    dir: "rtl", tagline: "پلاتفۆرمی خوێندنی زیرەک",
    nav_home: "سەرەتا", nav_library: "کتێبەکان", nav_tutor: "مامۆستای AI", nav_progress: "پێشکەوتن", nav_settings: "ڕێکخستنەکان",
    server_ok: "سێرڤەر پەیوەستە", server_bad: "پەیوەندی بە سێرڤەر نییە", offline: "ئینتەرنێتت نییە. هەندێک بەش کار ناکەن.",
    welcome: "بەخێربێیت", hero_title: "فێربوونی زیرەک، بە کتێبەکانی خۆت", hero_text: "پرسیار بکە، کتێبەکان بخوێنەوە، تاقیکردنەوە بکە و پێشکەوتنی خۆت ببینە.",
    open_tutor: "پرسیار لە مامۆستا بکە", card_lib: "کتێبخانە", card_lib_t: "کتێبەکانی پۆل و وانەکان بدۆزەرەوە.", card_tutor: "مامۆستای AI", card_tutor_t: "وەڵامی هەنگاو بە هەنگاو بە کوردی، عەرەبی یان ئینگلیزی.", card_prog: "پێشکەوتنم", card_prog_t: "وانە، تاقیکردنەوە و چالاکییەکانت.",
    stat_books: "کتێب", stat_lessons: "وانەی تەواوکراو", stat_quizzes: "تاقیکردنەوە", stat_asked: "پرسیار",
    lib_title: "کتێبخانە", search: "گەڕان...", all_grades: "هەموو پۆلەکان", all_subjects: "هەموو وانەکان", view: "بینین", download: "داگرتن", grade: "پۆل", subject: "وانە",
    loading: "چاوەڕێ بکە...", retry: "دووبارە هەوڵ بدەرەوە",
    lib_empty: "هێشتا هیچ کتێبێک بارنەکراوە.", lib_empty_hint: "کتێبی PDF لە فۆڵدەری textbooks/<پۆل>/<وانە>/ دابنێ، یان لە بەشی «بەڕێوەبردنی کتێبەکان» لە خوارەوە باری بکە.",
    lib_none_match: "هیچ کتێبێک لەگەڵ گەڕانەکەت ناگونجێت.", lib_error: "نەتوانرا کتێبەکان باربکرێن.",
    manage: "بەڕێوەبردنی کتێبەکان (خاوەنی ماڵپەڕ)", admin_token: "ADMIN_TOKEN", file: "فایلی PDF", upload: "بارکردن", delete: "سڕینەوە", confirm_del: "دڵنیایت لە سڕینەوەی ئەم کتێبە؟",
    uploads_off: "بارکردن لەسەر سێرڤەر ناچالاکە: ADMIN_TOKEN دانەنراوە.", uploaded: "کتێبەکە بارکرا.", deleted: "کتێبەکە سڕایەوە.", pick_file: "فایلێک هەڵبژێرە.",
    slug_hint: "پۆل و وانە بە ئینگلیزی، بۆ نموونە grade-12 و physics",
    tutor_title: "مامۆستای AI", ask_ph: "پرسیارەکەت لێرە بنووسە...", send: "ناردن", thinking: "مامۆستا بیر دەکاتەوە...", all_langs_auto: "هەمان زمانی پرسیار",
    answer_lang: "زمانی وەڵام", sources: "سەرچاوەکان", mark_learned: "وەک وانەی تەواوکراو تۆمار بکە", learned_ok: "وانەکە تۆمار کرا.", learned_dup: "ئەم وانەیە پێشتر تۆمار کراوە.",
    tutor_empty: "پرسیارێک بنووسە؛ بۆ نموونە: یاسای دووەمی نیوتن ڕوون بکەرەوە.", net_err: "پەیوەندی نەکرا. ئینتەرنێتەکەت بپشکنە.", too_many: "زۆر داواکاریت ناردووە. کەمێک چاوەڕێ بکە.",
    ai_off: "AI ئامادە نییە: GEMINI_API_KEY لە سێرڤەر دانەنراوە.",
    prog_title: "پێشکەوتنم", prog_note: "ئەم ژمارانە تەنها لەسەر ئەم وێبگەڕە و ئامێرە تۆمار دەکرێن.", lessons: "وانە تەواوکراوەکان", no_lessons: "هێشتا هیچ وانەیەک تۆمار نەکراوە.",
    quizzes: "ئەنجامی تاقیکردنەوەکان", no_quizzes: "هێشتا تاقیکردنەوەیەکت نەکردووە.", accuracy: "ڕێژەی دروستی", recent: "دوایین چالاکییەکان", no_recent: "هێشتا چالاکییەک نییە.",
    add_lesson: "تۆمارکردنی وانە", lesson_ph: "ناوی وانەکە", quiz_new: "تاقیکردنەوەی نوێ", quiz_topic: "بابەتی تاقیکردنەوە", quiz_make: "دروستکردن", quiz_submit: "ئەنجام ببینە", quiz_score: "ئەنجامت", quiz_saved: "ئەنجامەکە تۆمار کرا.", quiz_answer_all: "هەموو پرسیارەکان وەڵام بدەرەوە.",
    settings_title: "ڕێکخستنەکان", ui_lang: "زمانی ڕووکار", sys_status: "دۆخی سیستەم", gemini: "Gemini AI", telegram: "بۆتی تێلیگرام", yes: "ئامادەیە", no: "ئامادە نییە",
    ask_kind: "پرسیار", quiz_kind: "تاقیکردنەوە", lesson_kind: "وانە", unexpected: "کێشەیەکی چاوەڕواننەکراو ڕوویدا. لاپەڕەکە نوێ بکەرەوە.",
    open_bot: "بۆتی تێلیگرام: @Study_with_future_bot", other: "هیتر", general: "گشتی",
  },
  ar: {
    dir: "rtl", tagline: "منصة تعلم ذكية",
    nav_home: "الرئيسية", nav_library: "الكتب", nav_tutor: "المعلم الذكي", nav_progress: "التقدم", nav_settings: "الإعدادات",
    server_ok: "الخادم متصل", server_bad: "لا يوجد اتصال بالخادم", offline: "لا يوجد اتصال بالإنترنت. بعض الأقسام لن تعمل.",
    welcome: "مرحبا بك", hero_title: "تعلم ذكي بكتبك المدرسية", hero_text: "اسأل، اقرأ الكتب، اختبر نفسك وتابع تقدمك.",
    open_tutor: "اسأل المعلم", card_lib: "المكتبة", card_lib_t: "ابحث عن كتب الصفوف والمواد.", card_tutor: "المعلم الذكي", card_tutor_t: "إجابات خطوة بخطوة بالكردية أو العربية أو الإنجليزية.", card_prog: "تقدمي", card_prog_t: "دروسك واختباراتك ونشاطك.",
    stat_books: "كتاب", stat_lessons: "درس مكتمل", stat_quizzes: "اختبار", stat_asked: "سؤال",
    lib_title: "المكتبة", search: "بحث...", all_grades: "كل الصفوف", all_subjects: "كل المواد", view: "عرض", download: "تنزيل", grade: "الصف", subject: "المادة",
    loading: "جار التحميل...", retry: "إعادة المحاولة",
    lib_empty: "لم يتم رفع أي كتاب بعد.", lib_empty_hint: "ضع ملفات PDF في textbooks/<الصف>/<المادة>/ أو ارفعها من قسم «إدارة الكتب» أدناه.",
    lib_none_match: "لا توجد كتب تطابق بحثك.", lib_error: "تعذر تحميل الكتب.",
    manage: "إدارة الكتب (مالك الموقع)", admin_token: "ADMIN_TOKEN", file: "ملف PDF", upload: "رفع", delete: "حذف", confirm_del: "هل تريد حذف هذا الكتاب؟",
    uploads_off: "الرفع معطل على الخادم: لم يتم ضبط ADMIN_TOKEN.", uploaded: "تم رفع الكتاب.", deleted: "تم حذف الكتاب.", pick_file: "اختر ملفا.",
    slug_hint: "اكتب الصف والمادة بالإنجليزية مثل grade-12 و physics",
    tutor_title: "المعلم الذكي", ask_ph: "اكتب سؤالك هنا...", send: "إرسال", thinking: "المعلم يفكر...", all_langs_auto: "نفس لغة السؤال",
    answer_lang: "لغة الإجابة", sources: "المصادر", mark_learned: "سجل كدرس مكتمل", learned_ok: "تم تسجيل الدرس.", learned_dup: "هذا الدرس مسجل مسبقا.",
    tutor_empty: "اكتب سؤالا، مثل: اشرح قانون نيوتن الثاني.", net_err: "تعذر الاتصال. تحقق من الإنترنت.", too_many: "أرسلت طلبات كثيرة. انتظر قليلا.",
    ai_off: "المعلم الذكي غير جاهز: لم يتم ضبط GEMINI_API_KEY على الخادم.",
    prog_title: "تقدمي", prog_note: "تحفظ هذه الأرقام لهذا المتصفح والجهاز فقط.", lessons: "الدروس المكتملة", no_lessons: "لم يتم تسجيل أي درس بعد.",
    quizzes: "نتائج الاختبارات", no_quizzes: "لم تجر أي اختبار بعد.", accuracy: "نسبة الصحة", recent: "آخر النشاطات", no_recent: "لا يوجد نشاط بعد.",
    add_lesson: "تسجيل درس", lesson_ph: "اسم الدرس", quiz_new: "اختبار جديد", quiz_topic: "موضوع الاختبار", quiz_make: "إنشاء", quiz_submit: "عرض النتيجة", quiz_score: "نتيجتك", quiz_saved: "تم حفظ النتيجة.", quiz_answer_all: "أجب عن كل الأسئلة.",
    settings_title: "الإعدادات", ui_lang: "لغة الواجهة", sys_status: "حالة النظام", gemini: "Gemini AI", telegram: "بوت تيليجرام", yes: "جاهز", no: "غير جاهز",
    ask_kind: "سؤال", quiz_kind: "اختبار", lesson_kind: "درس", unexpected: "حدث خطأ غير متوقع. أعد تحميل الصفحة.",
    open_bot: "بوت تيليجرام: @Study_with_future_bot", other: "أخرى", general: "عام",
  },
  en: {
    dir: "ltr", tagline: "Smart learning platform",
    nav_home: "Home", nav_library: "Library", nav_tutor: "AI Tutor", nav_progress: "Progress", nav_settings: "Settings",
    server_ok: "Server connected", server_bad: "Server unreachable", offline: "You are offline. Some sections will not work.",
    welcome: "Welcome", hero_title: "Learn smarter with your own textbooks", hero_text: "Ask questions, read your books, take quizzes and track your progress.",
    open_tutor: "Ask the tutor", card_lib: "Library", card_lib_t: "Find textbooks by grade and subject.", card_tutor: "AI Tutor", card_tutor_t: "Step-by-step answers in Kurdish, Arabic or English.", card_prog: "My progress", card_prog_t: "Your lessons, quizzes and activity.",
    stat_books: "Books", stat_lessons: "Lessons completed", stat_quizzes: "Quizzes", stat_asked: "Questions asked",
    lib_title: "Library", search: "Search...", all_grades: "All grades", all_subjects: "All subjects", view: "View", download: "Download", grade: "Grade", subject: "Subject",
    loading: "Loading...", retry: "Try again",
    lib_empty: "No books have been uploaded yet.", lib_empty_hint: "Put PDF files in textbooks/<grade>/<subject>/ or upload them from “Manage books” below.",
    lib_none_match: "No books match your search.", lib_error: "Could not load the books.",
    manage: "Manage books (site owner)", admin_token: "ADMIN_TOKEN", file: "PDF file", upload: "Upload", delete: "Delete", confirm_del: "Delete this book?",
    uploads_off: "Uploads are disabled on the server: ADMIN_TOKEN is not set.", uploaded: "Book uploaded.", deleted: "Book deleted.", pick_file: "Choose a file.",
    slug_hint: "Use English for grade and subject, e.g. grade-12 and physics",
    tutor_title: "AI Tutor", ask_ph: "Type your question here...", send: "Send", thinking: "The tutor is thinking...", all_langs_auto: "Same language as the question",
    answer_lang: "Answer language", sources: "Sources", mark_learned: "Mark as completed lesson", learned_ok: "Lesson recorded.", learned_dup: "This lesson is already recorded.",
    tutor_empty: "Ask a question, for example: Explain Newton's second law.", net_err: "Could not connect. Check your internet.", too_many: "Too many requests. Please wait a moment.",
    ai_off: "The AI tutor is not configured: GEMINI_API_KEY is not set on the server.",
    prog_title: "My progress", prog_note: "These numbers are stored for this browser and device only.", lessons: "Completed lessons", no_lessons: "No lessons recorded yet.",
    quizzes: "Quiz results", no_quizzes: "You have not taken a quiz yet.", accuracy: "Quiz accuracy", recent: "Recent activity", no_recent: "No activity yet.",
    add_lesson: "Record a lesson", lesson_ph: "Lesson name", quiz_new: "New quiz", quiz_topic: "Quiz topic", quiz_make: "Create", quiz_submit: "See my score", quiz_score: "Your score", quiz_saved: "Result saved.", quiz_answer_all: "Answer every question.",
    settings_title: "Settings", ui_lang: "Interface language", sys_status: "System status", gemini: "Gemini AI", telegram: "Telegram bot", yes: "Ready", no: "Not ready",
    ask_kind: "Question", quiz_kind: "Quiz", lesson_kind: "Lesson", unexpected: "An unexpected error occurred. Reload the page.",
    open_bot: "Telegram bot: @Study_with_future_bot", other: "Other", general: "General",
  },
};
const SUBJECTS = {
  physics: { ckb: "فیزیا", ar: "الفيزياء", en: "Physics" }, chemistry: { ckb: "کیمیا", ar: "الكيمياء", en: "Chemistry" },
  biology: { ckb: "بایۆلۆجی", ar: "الأحياء", en: "Biology" }, mathematics: { ckb: "بیرکاری", ar: "الرياضيات", en: "Mathematics" },
  english: { ckb: "ئینگلیزی", ar: "الإنجليزية", en: "English" }, arabic: { ckb: "عەرەبی", ar: "العربية", en: "Arabic" },
  kurdish: { ckb: "کوردی", ar: "الكردية", en: "Kurdish" },
};
const DEFAULT_SUBJECTS = ["physics", "chemistry", "biology", "mathematics"];

const $ = (s, r = document) => r.querySelector(s);
let lang = localStorage.getItem("swf_lang");
if (!I18N[lang]) lang = "ckb";
const t = (k) => (I18N[lang][k] ?? I18N.en[k] ?? k);
const nf = () => new Intl.NumberFormat(lang === "en" ? "en" : lang === "ar" ? "ar-EG" : "ckb");

function clientId() {
  let id = localStorage.getItem("swf_client");
  if (!id || !/^[A-Za-z0-9-]{16,64}$/.test(id)) {
    id = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + "-" + Math.random().toString(16).slice(2) + "0000000000");
    localStorage.setItem("swf_client", id);
  }
  return id;
}

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "text") el.textContent = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return el;
}
const spinner = (text) => h("div", { class: "state" }, h("span", { class: "spinner" }), text || t("loading"));
const errState = (text, retry) => h("div", { class: "state err" }, h("p", { text }), retry ? h("button", { class: "btn small", onclick: retry, text: t("retry") }) : null);

function toast(text) {
  const el = h("div", { class: "toast", role: "status", text });
  document.body.append(el);
  setTimeout(() => el.remove(), 3500);
}

async function api(path, opts = {}) {
  const headers = { "X-Client-Id": clientId(), ...(opts.headers || {}) };
  let body = opts.body;
  if (body && !(body instanceof FormData)) { headers["Content-Type"] = "application/json"; body = JSON.stringify(body); }
  let res;
  try { res = await fetch(path, { method: opts.method || "GET", headers, body }); }
  catch { const e = new Error(t("net_err")); e.network = true; throw e; }
  let data = null;
  try { data = await res.json(); } catch { /* non-JSON */ }
  if (!res.ok) {
    const e = new Error((data && (data.answer || data.message || data.detail)) || ("HTTP " + res.status));
    e.status = res.status; e.data = data;
    throw e;
  }
  return data;
}

const gradeLabel = (g) => { const m = /^grade-(\d+)$/.exec(g); return m ? t("grade") + " " + nf().format(+m[1]) : g === "other" ? t("other") : g; };
const subjectLabel = (s) => (SUBJECTS[s] && SUBJECTS[s][lang]) || (s === "general" ? t("general") : s.replace(/[-_]+/g, " "));
const fmtSize = (b) => (b < 1048576 ? Math.max(1, Math.round(b / 1024)) + " KB" : (b / 1048576).toFixed(1) + " MB");
const fmtDate = (s) => { try { return new Date(s.replace(" ", "T") + "Z").toLocaleDateString(lang === "en" ? "en" : lang === "ar" ? "ar" : "ckb"); } catch { return s; } };

/* ---------------- Views ---------------- */
const view = () => $("#view");
let healthCache = null;
const state = { books: null, tutorLog: [], tutorSel: { grade: "", subject: "", answerLang: "auto" } };

async function getBooks(force) {
  if (!state.books || force) state.books = await api("/api/books");
  return state.books;
}

async function viewHome() {
  const root = view();
  root.replaceChildren(h("div", { class: "hero" },
    h("div", {}, h("span", { class: "pill", text: "✦ " + t("welcome") }), h("h1", { text: t("hero_title") }), h("p", { text: t("hero_text") }),
      h("a", { class: "btn primary", href: "#/tutor", text: t("open_tutor") })),
    h("div", { class: "big", "aria-hidden": "true", text: "📚" })));
  const stats = h("div", { class: "grid g4 stats section" });
  const cards = h("div", { class: "grid g3 section" },
    h("a", { class: "card", href: "#/library" }, h("h3", { text: "▤ " + t("card_lib") }), h("p", { text: t("card_lib_t") })),
    h("a", { class: "card", href: "#/tutor" }, h("h3", { text: "✦ " + t("card_tutor") }), h("p", { text: t("card_tutor_t") })),
    h("a", { class: "card", href: "#/progress" }, h("h3", { text: "▥ " + t("card_prog") }), h("p", { text: t("card_prog_t") })));
  root.append(stats, cards, h("p", { class: "section eyebrow", text: t("open_bot") }));
  stats.append(spinner());
  const [books, prog] = await Promise.allSettled([getBooks(), api("/api/progress")]);
  const stat = (n, label) => h("div", { class: "card stat" }, h("b", { text: n == null ? "—" : nf().format(n) }), h("span", { text: label }));
  const p = prog.status === "fulfilled" ? prog.value.totals : {};
  stats.replaceChildren(
    stat(books.status === "fulfilled" ? books.value.count : null, t("stat_books")),
    stat(p.lessons_completed, t("stat_lessons")), stat(p.quizzes_taken, t("stat_quizzes")), stat(p.questions_asked, t("stat_asked")));
}

async function viewLibrary() {
  const root = view();
  root.replaceChildren(h("h1", { text: t("lib_title") }), spinner());
  let data;
  try { data = await getBooks(true); }
  catch (e) { root.replaceChildren(h("h1", { text: t("lib_title") }), errState(t("lib_error") + (e.network ? " " + e.message : ""), viewLibrary)); return; }
  const health = await loadHealth();

  const q = h("input", { class: "grow", type: "search", placeholder: t("search"), "aria-label": t("search") });
  const gSel = h("select", { "aria-label": t("grade") }, h("option", { value: "", text: t("all_grades") }),
    Object.keys(data.grades).map((g) => h("option", { value: g, text: gradeLabel(g) })));
  const sSel = h("select", { "aria-label": t("subject") });
  const list = h("div", { class: "grid g3" });
  const fillSubjects = () => {
    const subs = new Set(); for (const b of data.items) if (!gSel.value || b.grade === gSel.value) subs.add(b.subject);
    const cur = sSel.value; sSel.replaceChildren(h("option", { value: "", text: t("all_subjects") }), [...subs].sort().map((s) => h("option", { value: s, text: subjectLabel(s) })));
    if (subs.has(cur)) sSel.value = cur;
  };
  const token = () => sessionStorage.getItem("swf_admin") || "";
  const render = () => {
    const term = q.value.trim().toLowerCase();
    const items = data.items.filter((b) => (!gSel.value || b.grade === gSel.value) && (!sSel.value || b.subject === sSel.value) &&
      (!term || (b.title + " " + b.filename).toLowerCase().includes(term)));
    if (!data.items.length) { list.className = ""; list.replaceChildren(h("div", { class: "state" }, h("p", { text: t("lib_empty") }), h("p", { text: t("lib_empty_hint") }))); return; }
    if (!items.length) { list.className = ""; list.replaceChildren(h("div", { class: "state", text: t("lib_none_match") })); return; }
    list.className = "grid g3";
    list.replaceChildren(...items.map((b) => {
      const url = "/files/" + b.path.split("/").map(encodeURIComponent).join("/");
      return h("div", { class: "card book" }, h("h3", { text: b.title }),
        h("div", { class: "tags" }, h("span", { class: "tag", text: gradeLabel(b.grade) }), h("span", { class: "tag", text: subjectLabel(b.subject) }), h("span", { class: "tag", text: fmtSize(b.size_bytes) })),
        h("div", { class: "actions" },
          h("a", { class: "btn small primary", href: url, target: "_blank", rel: "noopener", text: t("view") }),
          h("a", { class: "btn small", href: url + "?download=1", text: t("download") }),
          token() ? h("button", { class: "btn small danger", text: t("delete"), onclick: async () => {
            if (!confirm(t("confirm_del"))) return;
            try { await api("/api/books/" + b.path.split("/").map(encodeURIComponent).join("/"), { method: "DELETE", headers: { "X-Admin-Token": token() } }); toast(t("deleted")); viewLibrary(); }
            catch (e) { toast(e.message); }
          } }) : null));
    }));
  };
  gSel.addEventListener("change", () => { fillSubjects(); render(); });
  sSel.addEventListener("change", render); q.addEventListener("input", render);
  fillSubjects(); render();

  const manage = h("details", { class: "card section" }, h("summary", { text: t("manage") }));
  if (!health || !health.uploads_enabled) manage.append(h("p", { class: "section", text: t("uploads_off") }));
  else {
    const tok = h("input", { type: "password", placeholder: t("admin_token"), autocomplete: "off", value: token() });
    tok.addEventListener("change", () => { sessionStorage.setItem("swf_admin", tok.value.trim()); render(); });
    const g = h("input", { placeholder: t("grade") + " (grade-12)", dir: "ltr" });
    const s = h("input", { placeholder: t("subject") + " (physics)", dir: "ltr" });
    const f = h("input", { type: "file", accept: "application/pdf,.pdf", "aria-label": t("file") });
    const btn = h("button", { class: "btn primary", text: t("upload") });
    btn.addEventListener("click", async () => {
      if (!f.files[0]) return toast(t("pick_file"));
      sessionStorage.setItem("swf_admin", tok.value.trim());
      const fd = new FormData(); fd.append("grade", g.value); fd.append("subject", s.value); fd.append("file", f.files[0]);
      btn.disabled = true;
      try { await api("/api/books/upload", { method: "POST", body: fd, headers: { "X-Admin-Token": tok.value.trim() } }); toast(t("uploaded")); viewLibrary(); }
      catch (e) { toast(e.message); } finally { btn.disabled = false; }
    });
    manage.append(h("p", { class: "eyebrow", text: t("slug_hint") }), h("div", { class: "toolbar" }, tok, g, s, f, btn));
  }
  root.replaceChildren(h("h1", { text: t("lib_title") }), h("div", { class: "toolbar" }, q, gSel, sSel), list, manage);
}

async function loadHealth() {
  try { healthCache = await api("/api/health"); } catch { healthCache = null; }
  return healthCache;
}

function viewTutor() {
  const root = view();
  const sel = state.tutorSel;
  const gradeSel = h("select", { "aria-label": t("grade") }, h("option", { value: "", text: t("all_grades") }),
    Array.from({ length: 12 }, (_, i) => h("option", { value: "grade-" + (i + 1), text: gradeLabel("grade-" + (i + 1)) })));
  const subjSel = h("select", { "aria-label": t("subject") }, h("option", { value: "", text: t("all_subjects") }),
    DEFAULT_SUBJECTS.map((s) => h("option", { value: s, text: subjectLabel(s) })));
  const langSel = h("select", { "aria-label": t("answer_lang") }, h("option", { value: "auto", text: t("all_langs_auto") }),
    h("option", { value: "ckb", text: "کوردی سۆرانی" }), h("option", { value: "ar", text: "العربية" }), h("option", { value: "en", text: "English" }));
  gradeSel.value = sel.grade; subjSel.value = sel.subject; langSel.value = sel.answerLang;
  for (const [el, k] of [[gradeSel, "grade"], [subjSel, "subject"], [langSel, "answerLang"]]) el.addEventListener("change", () => { sel[k] = el.value; });

  const msgs = h("div", { class: "msgs", role: "log" });
  const ta = h("textarea", { placeholder: t("ask_ph"), "aria-label": t("ask_ph"), maxlength: 2000, rows: 1 });
  const send = h("button", { class: "btn primary", text: t("send") });
  const add = (kind, text, extra) => {
    const m = h("div", { class: "msg " + kind }, text, extra || null); msgs.append(m); msgs.scrollTop = msgs.scrollHeight; return m;
  };
  if (!state.tutorLog.length) msgs.append(h("div", { class: "state", text: t("tutor_empty") }));
  for (const m of state.tutorLog) add(m.kind, m.text, m.sources ? sourcesEl(m.sources) : null);

  function sourcesEl(src) {
    return src && src.length ? h("small", { text: t("sources") + ": " + src.map((s) => s.file + " (p." + s.page + ")").join(" · ") }) : null;
  }
  async function submit() {
    const question = ta.value.trim();
    if (question.length < 2 || send.disabled) return;
    $(".state", msgs)?.remove();
    ta.value = ""; send.disabled = true;
    add("user", question); state.tutorLog.push({ kind: "user", text: question });
    const wait = add("bot", t("thinking"));
    try {
      const r = await api("/api/tutor", { method: "POST", body: { question, lang: sel.answerLang, grade: sel.grade, subject: sel.subject } });
      wait.replaceChildren(r.answer);
      const sEl = sourcesEl(r.sources); if (sEl) wait.append(sEl);
      const learn = h("button", { class: "btn small", style: "margin-top:8px", text: t("mark_learned") });
      learn.addEventListener("click", async () => {
        try { const x = await api("/api/progress/lesson", { method: "POST", body: { topic: question.slice(0, 200), grade: sel.grade, subject: sel.subject } }); toast(x.created ? t("learned_ok") : t("learned_dup")); learn.disabled = true; }
        catch (e) { toast(e.message); }
      });
      wait.append(h("div", {}, learn));
      state.tutorLog.push({ kind: "bot", text: r.answer, sources: r.sources });
    } catch (e) {
      let text = e.message;
      if (e.status === 429 && !(e.data && e.data.answer)) text = t("too_many");
      if (e.data && e.data.error === "no_key") text = t("ai_off");
      wait.className = "msg bot err"; wait.replaceChildren(text);
    } finally { send.disabled = false; ta.focus(); msgs.scrollTop = msgs.scrollHeight; }
  }
  send.addEventListener("click", submit);
  ta.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); submit(); } });
  root.replaceChildren(h("h1", { text: t("tutor_title") }), h("div", { class: "toolbar" }, gradeSel, subjSel, langSel),
    h("div", { class: "chat" }, msgs, h("div", { class: "composer" }, ta, send)));
}

async function viewProgress() {
  const root = view();
  root.replaceChildren(h("h1", { text: t("prog_title") }), spinner());
  let d;
  try { d = await api("/api/progress"); } catch (e) { root.replaceChildren(h("h1", { text: t("prog_title") }), errState(e.message, viewProgress)); return; }
  const T = d.totals;
  const stat = (n, label) => h("div", { class: "card stat" }, h("b", { text: n == null ? "—" : nf().format(n) }), h("span", { text: label }));
  const lessonInput = h("input", { class: "grow", placeholder: t("lesson_ph"), maxlength: 200 });
  const addBtn = h("button", { class: "btn", text: t("add_lesson") });
  addBtn.addEventListener("click", async () => {
    if (lessonInput.value.trim().length < 2) return;
    try { const x = await api("/api/progress/lesson", { method: "POST", body: { topic: lessonInput.value.trim() } }); toast(x.created ? t("learned_ok") : t("learned_dup")); viewProgress(); }
    catch (e) { toast(e.message); }
  });
  const lessons = d.lessons.length ? h("ul", { class: "list" }, d.lessons.map((l) => h("li", {},
    h("span", {}, l.topic, l.subject ? h("small", { text: "  · " + subjectLabel(l.subject) }) : null, h("small", { text: "  · " + fmtDate(l.created_at) })),
    h("button", { class: "btn small danger", text: "✕", "aria-label": t("delete"), onclick: async () => { try { await api("/api/progress/lesson/" + l.id, { method: "DELETE" }); viewProgress(); } catch (e) { toast(e.message); } } }))))
    : h("div", { class: "state", text: t("no_lessons") });
  const quizzes = d.quizzes.length ? h("ul", { class: "list" }, d.quizzes.slice(0, 15).map((q) => h("li", {}, h("span", { text: q.topic || "—" }), h("span", {}, h("b", { text: nf().format(q.score) + "/" + nf().format(q.total) }), h("small", { text: "  " + fmtDate(q.created_at) })))))
    : h("div", { class: "state", text: t("no_quizzes") });
  const kinds = { ask: t("ask_kind") };
  const recent = d.recent.length ? h("ul", { class: "list" }, d.recent.map((r) => h("li", {}, h("span", { text: (kinds[r.kind] || r.kind) + ": " + r.detail }), h("small", { text: fmtDate(r.created_at) }))))
    : h("div", { class: "state", text: t("no_recent") });
  const quizBox = h("div", {});
  root.replaceChildren(h("h1", { text: t("prog_title") }), h("p", { class: "eyebrow", text: t("prog_note") }),
    h("div", { class: "grid g4 stats" }, stat(T.lessons_completed, t("stat_lessons")), stat(T.quizzes_taken, t("stat_quizzes")), stat(T.questions_asked, t("stat_asked")),
      stat(T.quiz_accuracy_percent == null ? null : T.quiz_accuracy_percent, t("accuracy") + (T.quiz_accuracy_percent == null ? "" : " %"))),
    h("div", { class: "section card" }, h("h2", { text: t("quiz_new") }), quizBox),
    h("div", { class: "section" }, h("h2", { text: t("lessons") }), h("div", { class: "toolbar" }, lessonInput, addBtn), lessons),
    h("div", { class: "section" }, h("h2", { text: t("quizzes") }), quizzes),
    h("div", { class: "section" }, h("h2", { text: t("recent") }), recent));
  renderQuizStart(quizBox);
}

function renderQuizStart(box) {
  const topic = h("input", { class: "grow", placeholder: t("quiz_topic"), maxlength: 200 });
  const go = h("button", { class: "btn primary", text: t("quiz_make") });
  go.addEventListener("click", async () => {
    const tp = topic.value.trim(); if (tp.length < 2) return;
    go.disabled = true; box.append(spinner(t("loading")));
    try {
      const sel = state.tutorSel;
      const r = await api("/api/quiz", { method: "POST", body: { topic: tp, lang: lang, grade: sel.grade, subject: sel.subject, count: 5 } });
      renderQuiz(box, tp, r.questions);
    } catch (e) {
      box.replaceChildren(h("div", { class: "toolbar" }, topic, go), errState(e.data && e.data.error === "no_key" ? t("ai_off") : e.status === 429 ? t("too_many") : e.message));
      go.disabled = false;
    }
  });
  box.replaceChildren(h("div", { class: "toolbar" }, topic, go));
}

function renderQuiz(box, topic, questions) {
  const picks = new Array(questions.length).fill(null);
  const nodes = questions.map((q, qi) => {
    const opts = q.options.map((o, oi) => {
      const b = h("button", { class: "opt", type: "button", text: o });
      b.addEventListener("click", () => { if (done) return; picks[qi] = oi; opts.forEach((x, i) => x.classList.toggle("sel", i === oi)); });
      return b;
    });
    return { q, opts, expl: h("div", { class: "expl" }), el: h("div", { class: "quiz-q" }, h("p", { text: (qi + 1) + ". " + q.q }), opts) };
  });
  let done = false;
  const submit = h("button", { class: "btn primary", text: t("quiz_submit") });
  const result = h("p", {});
  submit.addEventListener("click", async () => {
    if (picks.includes(null)) return toast(t("quiz_answer_all"));
    done = true; submit.disabled = true; let score = 0;
    nodes.forEach((n, i) => {
      n.opts.forEach((b, oi) => { b.classList.remove("sel"); if (oi === n.q.answer_index) b.classList.add("right"); else if (oi === picks[i]) b.classList.add("wrong"); });
      if (picks[i] === n.q.answer_index) score++;
      if (n.q.explanation) { n.expl.textContent = n.q.explanation; n.el.append(n.expl); }
    });
    result.textContent = t("quiz_score") + ": " + nf().format(score) + "/" + nf().format(questions.length);
    try { await api("/api/progress/quiz", { method: "POST", body: { topic, grade: state.tutorSel.grade, subject: state.tutorSel.subject, score, total: questions.length } }); toast(t("quiz_saved")); }
    catch (e) { toast(e.message); }
  });
  box.replaceChildren(h("h3", { text: topic }), nodes.map((n) => n.el), submit, result);
}

function viewSettings() {
  const sel = h("select", { "aria-label": t("ui_lang") }, [["ckb", "کوردی سۆرانی"], ["ar", "العربية"], ["en", "English"]].map(([c, n]) => h("option", { value: c, text: n })));
  sel.value = lang;
  sel.addEventListener("change", () => { setLang(sel.value); route(); });
  const row = (label, ok) => h("li", {}, h("span", { text: label }), h("b", { text: ok == null ? "—" : ok ? t("yes") : t("no") }));
  const status = h("ul", { class: "list" });
  view().replaceChildren(h("h1", { text: t("settings_title") }),
    h("div", { class: "card" }, h("h2", { text: t("ui_lang") }), sel),
    h("div", { class: "card section" }, h("h2", { text: t("sys_status") }), status), h("p", { class: "eyebrow section", text: t("open_bot") }));
  loadHealth().then((hc) => status.replaceChildren(row(t("gemini"), hc && hc.gemini_configured), row(t("telegram"), hc && hc.telegram_polling === "running")));
}

/* ---------------- Shell ---------------- */
function setLang(code) {
  lang = code; localStorage.setItem("swf_lang", code);
  document.documentElement.lang = code; document.documentElement.dir = I18N[code].dir;
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  setServerStatus(healthCache != null);
}
function setServerStatus(ok) {
  $("#server-status").textContent = ok ? t("server_ok") : t("server_bad");
  $("#status-dot").className = "status-dot " + (ok ? "ok" : "bad");
}
const routes = { home: viewHome, library: viewLibrary, tutor: viewTutor, progress: viewProgress, settings: viewSettings };
async function route() {
  const name = (location.hash.replace(/^#\/?/, "") || "home").split("?")[0];
  const fn = routes[name] || viewHome;
  document.querySelectorAll(".nav-item").forEach((a) => a.classList.toggle("active", a.dataset.route === (routes[name] ? name : "home")));
  try { await fn(); } catch (e) { console.error(e); view().replaceChildren(errState(t("unexpected"), route)); }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
window.addEventListener("error", () => toast(t("unexpected")));
window.addEventListener("unhandledrejection", (e) => { console.error(e.reason); });
const banner = $("#banner");
function net() { banner.hidden = navigator.onLine; banner.textContent = t("offline"); }
window.addEventListener("online", net); window.addEventListener("offline", net);

setLang(lang); net(); route();
loadHealth().then((hc) => setServerStatus(!!hc));
setInterval(() => loadHealth().then((hc) => setServerStatus(!!hc)), 60000);
if ("serviceWorker" in navigator) window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
