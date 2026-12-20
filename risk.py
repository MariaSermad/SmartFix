"""SmartFix risk screening (low / moderate / high) in English, Urdu script and Roman Urdu.

Used by customer.py. Safety rules always win: the AI can raise a risk level but never lower it.
Native Urdu speakers should review the word lists before release."""
import json,re
from datetime import datetime,timezone
from database import get_connection

LEVELS={"low":0,"moderate":1,"high":2}
NAMES={v:k for k,v in LEVELS.items()}

# ---------- text normalisation (Urdu spelling variants, diacritics, spacing) ----------
_URDU_MAP=str.maketrans({"ي":"ی","ى":"ی","ك":"ک","ه":"ہ","ة":"ہ","ۃ":"ہ","ھ":"ہ","أ":"ا","إ":"ا","آ":"ا","ؤ":"و","ئ":"ی","ے":"ی"})
_MARKS=re.compile("[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
def normalize(text):
    t=_MARKS.sub("",(text or "").lower()).translate(_URDU_MAP)
    return re.sub(r"\s+"," ",t).strip()

def detect_language(text):
    """'ur' when the text is mostly Arabic/Urdu script, otherwise 'en' (Roman Urdu is handled by the word lists)."""
    letters=[c for c in text or "" if c.isalpha()]
    return "ur" if letters and sum("\u0600"<=c<="\u06FF" for c in letters)/len(letters)>.3 else "en"

# ---------- rule lists: hazard -> phrases (each is matched on normalised text) ----------
HIGH={
 "gas leak":["gas leak",r"\bgas\b.{0,25}(smell|odou?r|leak)",r"(smell|odou?r).{0,25}\bgas\b","gas ki boo","gas leak ho","گیس لیک","گیس کی بو","گیس نکل","گیس کا اخراج"],
 "fire or smoke":[r"\bsmoke\b",r"\bsmoking\b",r"\bfire\b","caught fire","on fire","dhuan","dhuaan","aag lag","aag lagi","دھواں","آگ لگ","آگ"],
 "burning smell":["burning smell","burnt smell","smell of burning","smells burnt","jalne ki boo","jalay ki boo","جلنے کی بو","جلی ہوئی بو","جلنے کی ب"],
 "sparks":[r"\bspark","short circuit","chingari","چنگاری","سپارک","شارٹ سرکٹ"],
 "electric shock":["electric shock","electrocut","getting shock","shock lag","current lag","karant lag","کرنٹ لگ","کرنٹ مار","بجلی کا جھٹکا"],
 "exposed wiring":["exposed wire","live wire","bare wire","wire nangi","taar nangi","ننگی تار","تار ننگی","کھلی تار"],
 "flooding near electricity":["flood","water near socket","water in socket","water on electric","paani aur bijli","پانی اور بجلی","سیلاب"],
 "brake or steering failure":["brake fail","brakes fail","no brakes","brakes not working","brake not working","brake pedal goes","brake nahi lag","brake kaam nahi","steering lock","steering fail","steering not working","بریک فیل","بریک نہیں لگ","بریک کام نہیں","بریک کام نہی","سٹیئرنگ فیل","اسٹیئرنگ فیل"],
 "fuel leak":["fuel leak","petrol leak","diesel leak","smell of petrol","petrol ki boo","پیٹرول لیک","پٹرول لیک","پیٹرول کی بو","ڈیزل لیک"],
 "swollen or overheating battery":["swollen battery","battery swelling","battery swollen","battery phool","battery bohat garam","battery overheating","بیٹری پھول","بیٹری بہت گرم","بیٹری گرم"],
 "refrigerant or airbag":["refrigerant leak","airbag","air bag","ریفریجرینٹ","ایئر بیگ","ایئربیگ"],
}
MODERATE={
 "brakes":[r"\bbrake",r"\bbrakes\b","بریک"],
 "steering or suspension":[r"\bsteering\b","سٹیئرنگ","اسٹیئرنگ"],
 "battery or charging":[r"\bbattery\b","بیٹری"],
 "electrical":[r"\bwiring\b",r"\belectric","tripping","trip ho","بجلی","وائرنگ"],
 "water leak":[r"\bleak","tapak","ٹپک","لیکیج","رس رہا"],
 "cooling or gas":["refrigerant","compressor","cooling gas","کمپریسر"],
}
def _hits(table,text):
    return [hazard for hazard,words in table.items() if any(re.search(normalize(w),text) for w in words)]

def rule_risk(text):
    t=normalize(text)
    high=_hits(HIGH,t)
    if high: return "high",high
    mod=_hits(MODERATE,t)
    return ("moderate",mod) if mod else ("low",[])

# ---------- AI layer: only ever raises the level ----------
CLASSIFY_PROMPT="""You are a safety screener for a repair marketplace in Pakistan. Read the customer's message (English, Urdu or Roman Urdu) about a {category} problem and classify the risk of the customer attempting any home fix.
high = danger to life or property (gas, fire, smoke, electric shock, brake/steering failure, fuel leak, flooding near electricity, swollen battery) -> no DIY at all.
moderate = a safe fix is possible only one small step at a time, a professional is likely needed.
low = simple, non-invasive checks only (restart, check plug, clean filter, look for leaks).
Reply with JSON only, no other text: {{"risk":"low|moderate|high","reasons":["..."],"unknowns":["..."]}}"""

def classify(text,category,ask=None):
    """Return {'level','reasons','unknowns','source'}. `ask` is the LLM function (defaults to ask_groq)."""
    level,reasons=rule_risk(text)
    if level=="high": return {"level":"high","reasons":reasons,"unknowns":[],"source":"rules"}
    try:
        if ask is None:
            from groq_client import ask_groq as ask
        raw=ask([{"role":"system","content":CLASSIFY_PROMPT.format(category=category)},{"role":"user","content":text}],temperature=0,max_tokens=200)
        data=json.loads(re.search(r"\{.*\}",raw,re.S).group(0))
        ai=data.get("risk","moderate").lower()
        if ai not in LEVELS: ai="moderate"
        final=NAMES[max(LEVELS[level],LEVELS[ai])]
        return {"level":final,"reasons":reasons+list(data.get("reasons",[])),"unknowns":list(data.get("unknowns",[])),"source":"rules+ai"}
    except Exception:
        # AI unavailable or unreadable: never fall back to "low" on unclear input
        return {"level":NAMES[max(LEVELS[level],LEVELS["moderate"])],"reasons":reasons,"unknowns":[],"source":"fallback"}

# ---------- fixed wording (not written by the AI) ----------
HIGH_MESSAGE={
 "en":"**This looks dangerous. Please do not try to fix it yourself.**\n\n- Stop using it now and keep a safe distance.\n- Do not touch wires, gas parts, fuel or brakes.\n- If anyone could be hurt, call emergency services (Rescue 1122 in Pakistan).\n- Contact a qualified professional. I can show you verified SmartFix technicians.",
 "ur":"**یہ مسئلہ خطرناک لگتا ہے۔ براہِ کرم خود مرمت کرنے کی کوشش نہ کریں۔**\n\n- اسے فوراً استعمال کرنا بند کریں اور محفوظ فاصلے پر رہیں۔\n- تاروں، گیس کے پرزوں، ایندھن یا بریک کو ہاتھ نہ لگائیں۔\n- اگر کسی کو نقصان کا خطرہ ہو تو ایمرجنسی سروس کو کال کریں (پاکستان میں ریسکیو 1122)۔\n- کسی مستند ماہر سے رابطہ کریں۔ میں آپ کو تصدیق شدہ سمارٹ فکس ٹیکنیشن دکھا سکتا ہوں۔",
}
CONSENT_LABEL={
 "en":"I agree to share this case summary with the technician I choose.",
 "ur":"میں اس کیس کا خلاصہ اپنے منتخب کردہ ٹیکنیشن کے ساتھ شیئر کرنے کی اجازت دیتا/دیتی ہوں۔",
}
RESOLVED_PROMPT={"en":"Did this fix the problem?","ur":"کیا اس سے مسئلہ حل ہو گیا؟"}
RESOLVED_YES={"en":"Yes, resolved","ur":"جی، حل ہو گیا"}
RESOLVED_NO={"en":"No / not sure","ur":"نہیں / یقین نہیں"}

def prompt_addendum(level,lang):
    """Extra rules appended to the AI system prompt for this turn."""
    parts=[]
    if lang=="ur": parts.append("Reply in clear, simple Urdu (Urdu script). Keep common technical words such as brake, battery, filter as people say them.")
    else: parts.append("Reply in the customer's language. If they write Roman Urdu, reply in simple Roman Urdu.")
    if level=="moderate": parts.append("RISK LEVEL: MODERATE. Give exactly ONE safe, non-invasive step, then ask the customer to tell you the result before giving another. Never give a list of steps.")
    else: parts.append("RISK LEVEL: LOW. You may give a short checklist of simple non-invasive checks (power, plug, filter, visible leaks), then ask whether it helped.")
    return "\n".join(parts)

# ---------- case ID and outcome (small additions to repair_requests; safe to run repeatedly) ----------
def ensure_case_columns():
    with get_connection() as c:
        have={r["name"] for r in c.execute("PRAGMA table_info(repair_requests)").fetchall()}
        for col,ddl in (("risk_level","TEXT DEFAULT 'low'"),("outcome","TEXT DEFAULT ''"),("handover_consent","INTEGER DEFAULT 0"),("language","TEXT DEFAULT 'en'")):
            if col not in have: c.execute(f"ALTER TABLE repair_requests ADD COLUMN {col} {ddl}")

def case_code(request_id,created_at=None):
    year=(created_at or datetime.now(timezone.utc).isoformat())[:4]
    return f"SF-{year}-{int(request_id):05d}"

def update_case(request_id,**fields):
    allowed={"risk_level","outcome","handover_consent","language","status","issue_description"}
    items=[(k,v) for k,v in fields.items() if k in allowed]
    if not items: return
    with get_connection() as c:
        c.execute(f"UPDATE repair_requests SET {','.join(k+'=?' for k,_ in items)} WHERE id=?",[v for _,v in items]+[request_id])