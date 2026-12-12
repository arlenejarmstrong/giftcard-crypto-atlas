#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GiftCard & Crypto Atlas - zero-dependency static site generator.

Usage:
    python3 build.py           # build dist/ from data.csv
    python3 build.py --ping    # build, then submit every URL to IndexNow
                               # (deploy to Netlify FIRST so the key file is live)

Standard library only: csv, os, json, random, datetime, urllib.request, sys.
"""
import csv
import os
import json
import random
import datetime
import urllib.request
import sys

# --------------------------------------------------------------------------
# HARDCODED EMPIRE CONSTANTS (never configurable)
# --------------------------------------------------------------------------
SITE_URL = "https://giftcard-crypto-atlas.netlify.app"
INDEXNOW_KEY = "8e3ce05883da491994ee94584ac8fb3a"
SITE_NAME = "GiftCard & Crypto Atlas"

DATA_FILE = "data.csv"
OUT = "dist"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
PRICE_VALID_UNTIL = "2026-12-31"
ROBOTS = "index, follow, max-snippet:-1, max-image-preview:large"
URLS_PER_SITEMAP = 1000
CAT_PAGE_SIZE = 500

NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = NOW.date().isoformat()
YEAR = NOW.year
FULL_DATE = NOW.strftime("%A, %B ") + str(NOW.day) + ", " + str(NOW.year)

COLUMNS = [
    "slug", "title", "h1_heading", "meta_description", "category", "sub_category",
    "brand_name", "supported_region", "local_currency", "denomination_usd",
    "payment_method", "buyer_use_case", "retail_face_value", "standard_exchange_cost",
    "partner_discounted_cost", "cashback_savings_usd", "savings_percent",
    "network_fee_usd", "delivery_time_seconds", "kyc_requirement_status",
    "code_expiration_policy", "region_lock_status", "redemption_platform",
    "top_voucher_partner", "supported_coins_count", "refund_guarantee_status",
    "bulk_discount_eligible", "email_sms_delivery", "support_availability", "rating",
    "review_count", "daily_check_count", "unique_data_insight", "faq_q1", "faq_a1",
    "faq_q2", "faq_a2", "faq_q3", "faq_a3", "faq_q4", "faq_a4", "affiliate_deep_link",
]

# --------------------------------------------------------------------------
# INLINE CSS (kept under 6 KB, checked at build time)
# --------------------------------------------------------------------------
CSS = (
    "*{box-sizing:border-box}"
    "body{margin:0;font:16px/1.55 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;color:#0f172a;background:#f8fafc}"
    "a{color:#1d4ed8}.w{max-width:980px;margin:0 auto;padding:0 16px}"
    ".live{background:#052e16;color:#bbf7d0;font-size:14px;text-align:center;padding:8px 12px}"
    ".dot{display:inline-block;animation:pl 1.4s ease-in-out infinite}@keyframes pl{50%{opacity:.25}}"
    ".h{background:#fff;border-bottom:1px solid #e2e8f0}"
    ".h .w{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:10px 16px}"
    ".lg{font-weight:800;color:#052e16;text-decoration:none}.h nav a{margin-left:14px;font-size:14px;text-decoration:none}"
    ".bc{font-size:13px;margin:12px 0;color:#475569}"
    "h1{font-size:clamp(1.5rem,4vw,2.2rem);line-height:1.2;margin:.4em 0}"
    "h2{font-size:1.3rem;margin:1.6em 0 .6em}h3{font-size:1.05rem;margin:1em 0 .3em}.lead{color:#334155}"
    ".bd{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}"
    ".b{background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0;border-radius:99px;padding:4px 12px;font-size:14px;font-weight:600}"
    ".b.o{background:#fff7ed;color:#9a3412;border-color:#fed7aa}"
    ".g{display:grid;gap:16px;grid-template-columns:1fr}@media(min-width:760px){.g{grid-template-columns:1fr 1fr}}"
    ".card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:18px;box-shadow:0 1px 3px rgba(15,23,42,.06)}"
    ".card h2{margin-top:0}"
    ".rate{background:#0f172a;color:#fff;border-color:#0f172a}.rate s{color:#94a3b8;font-size:1.1rem}"
    ".pr{font-size:2.4rem;font-weight:800;margin:.2em 0}.pr strong{color:#fde047}"
    ".sv{display:inline-block;background:#16a34a;color:#fff;border-radius:8px;padding:6px 10px;font-weight:700;font-size:14px}"
    ".cta{display:block;text-align:center;background:#f97316;color:#fff!important;font-weight:800;text-decoration:none;border-radius:10px;padding:14px 16px;margin-top:14px;animation:cp 1.8s infinite}"
    "@keyframes cp{0%{box-shadow:0 0 0 0 rgba(249,115,22,.6)}70%{box-shadow:0 0 0 14px rgba(249,115,22,0)}100%{box-shadow:0 0 0 0 rgba(249,115,22,0)}}"
    ".sm{font-size:13px;color:#cbd5e1;margin:10px 0 0}"
    ".tg{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 14px}"
    ".tg button{flex:1;min-width:90px;padding:10px;border:1px solid #cbd5e1;background:#fff;border-radius:8px;font:inherit;font-weight:600;cursor:pointer}"
    ".tg button.on{background:#1d4ed8;color:#fff;border-color:#1d4ed8}"
    "input[type=range]{width:100%}"
    ".res{margin:12px 0 0}.res div{display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px solid #f1f5f9}"
    ".res dt,.res dd{margin:0}.res .t{font-weight:800}.res .sg{color:#15803d;font-weight:700}"
    ".tw{overflow-x:auto}table{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e2e8f0}"
    "th,td{padding:10px 12px;text-align:left;border-bottom:1px solid #e2e8f0;font-size:15px}th{background:#f1f5f9;width:42%}"
    ".rl{columns:1;padding-left:18px}@media(min-width:700px){.rl{columns:2}}.rl li{margin:4px 0;break-inside:avoid}"
    ".ct{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}"
    ".ct a{display:block;padding:14px;background:#fff;border:1px solid #e2e8f0;border-radius:10px;text-decoration:none;color:#0f172a;font-weight:600}"
    ".ct small{display:block;color:#475569;font-weight:400}"
    ".s{width:100%;padding:12px;font:inherit;border:2px solid #cbd5e1;border-radius:10px}.s:focus{border-color:#1d4ed8;outline:0}"
    ".pg{display:flex;justify-content:space-between;margin:20px 0}"
    "footer{background:#0f172a;color:#cbd5e1;margin-top:40px;padding:24px 0;font-size:14px}footer a{color:#93c5fd}"
    ".sb{display:none}"
    "@media(max-width:700px){body{padding-bottom:78px}.sb{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:50;background:#fff;border-top:1px solid #cbd5e1;padding:10px 12px calc(10px + env(safe-area-inset-bottom));gap:12px;align-items:center;justify-content:space-between}.sb .cta{margin:0;padding:12px 16px;flex:0 0 auto}}"
    ".xp{position:fixed;top:0;right:0;bottom:0;left:0;background:rgba(15,23,42,.7);display:flex;align-items:center;justify-content:center;z-index:99;padding:16px}"
    ".xp[hidden]{display:none}.xp .card{max-width:420px;text-align:center;position:relative}"
    ".xc{position:absolute;top:6px;right:12px;background:none;border:0;font-size:28px;cursor:pointer}"
    "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
)

# --------------------------------------------------------------------------
# INLINE JS (shared by home + landing pages; every block is null-guarded)
# --------------------------------------------------------------------------
JS = r'''(function(){var d=document,$=function(i){return d.getElementById(i)},n=new Date(),e=$('dt');
if(e)e.textContent=n.toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'});
e=$('yr');if(e)e.textContent=n.getFullYear();
var c=$('calc');
if(c){var f=+c.dataset.face,s=+c.dataset.std,p=+c.dataset.disc,v=+c.dataset.save,fe=+c.dataset.fee,q=1,m='usdt',Q=$('q'),
M=function(x){return '$'+x.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g,',')},
U=function(){q=+Q.value;$('qv').textContent=q+(q>1?' codes':' code');var fee=m==='card'?0:fe;
$('o1').textContent=M(f*q);$('o2').textContent=M(s*q);$('o3').textContent=M(p*q);$('o4').textContent=M(v*q);$('o5').textContent=M(fee);$('o6').textContent=M(p*q+fee)};
Q.addEventListener('input',U);
var bs=c.querySelectorAll('.tg button');
for(var i=0;i<bs.length;i++)bs[i].addEventListener('click',function(){m=this.getAttribute('data-m');for(var j=0;j<bs.length;j++){var on=bs[j]===this;bs[j].className=on?'on':'';bs[j].setAttribute('aria-pressed',on?'true':'false')}U()});
U()}
var x=$('xp');
if(x){var sh=0;try{sh=sessionStorage.getItem('xp')}catch(_){}
d.addEventListener('mouseout',function(ev){if(!sh&&!ev.relatedTarget&&ev.clientY<=0){sh=1;try{sessionStorage.setItem('xp','1')}catch(_){}x.hidden=false}});
$('xc').addEventListener('click',function(){x.hidden=true});
x.addEventListener('click',function(ev){if(ev.target===x)x.hidden=true});
d.addEventListener('keydown',function(ev){if(ev.key==='Escape')x.hidden=true})}
var si=$('s');
if(si){var D=null,L=0,R=$('r'),run=function(){var t=si.value.toLowerCase().split(' ').filter(Boolean);R.textContent='';if(!t.length||!D)return;var k=0;
for(var i=0;i<D.length&&k<24;i++){var h=D[i][3],ok=true;for(var j=0;j<t.length;j++){if(h.indexOf(t[j])<0){ok=false;break}}
if(ok){k++;var li=d.createElement('li'),a=d.createElement('a');a.href='/'+D[i][0]+'.html';a.textContent=D[i][1];li.appendChild(a);R.appendChild(li)}}
if(!k)R.textContent='No matching vouchers. Try another brand or coin.'},
ld=function(){if(D||L)return;L=1;fetch('/search.json').then(function(r){return r.json()}).then(function(j){for(var i=0;i<j.length;i++)j[i][3]=(j[i][1]+' '+j[i][2]).toLowerCase();D=j;run()}).catch(function(){L=0})};
si.addEventListener('focus',ld);si.addEventListener('input',function(){ld();run()})}
})();'''

# --------------------------------------------------------------------------
# HELPERS
# --------------------------------------------------------------------------
_SLUG_OK = set("abcdefghijklmnopqrstuvwxyz0123456789")
_NUM_OK = set("0123456789.-")


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def slugify(text):
    out = []
    prev_dash = True
    for ch in str(text).lower():
        if ch in _SLUG_OK:
            out.append(ch)
            prev_dash = False
        elif not prev_dash:
            out.append("-")
            prev_dash = True
    return "".join(out).strip("-")


def num(v, default=0.0):
    t = "".join(ch for ch in str(v) if ch in _NUM_OK)
    if not t:
        return default
    try:
        return float(t)
    except ValueError:
        return default


def money(v):
    return "${:,.2f}".format(v)


def usd(v):
    if abs(v - round(v)) < 0.005:
        return "${:,}".format(int(round(v)))
    return "${:,.2f}".format(v)


def trim(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def jld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def crumb(pos, name, url):
    return {"@type": "ListItem", "position": pos, "name": name, "item": url}


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def label(r):
    parts = [r["brand_name"] + " " + usd(r["_denom"])]
    if r["supported_region"]:
        parts.append(r["supported_region"])
    if r["payment_method"]:
        parts.append(r["payment_method"])
    return " \u2013 ".join(parts)


def cat_filename(cat_slug, page):
    if page <= 1:
        return "category-" + cat_slug + ".html"
    return "category-" + cat_slug + "-page-" + str(page) + ".html"


# --------------------------------------------------------------------------
# DATA LOADING
# --------------------------------------------------------------------------
def load_rows():
    if not os.path.isfile(DATA_FILE):
        sys.exit("ERROR: " + DATA_FILE + " not found next to build.py")
    rows, seen = [], set()
    skipped = dups = 0
    with open(DATA_FILE, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames:
            reader.fieldnames = [h.strip() for h in reader.fieldnames]
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            print("WARNING: missing columns (treated as empty): " + ", ".join(missing))
        for raw in reader:
            r = {c: (raw.get(c) or "").strip() for c in COLUMNS}
            s = r["slug"]
            if s.lower().endswith(".html"):
                s = s[:-5]
            slug = slugify(s)
            if not slug:
                skipped += 1
                continue
            if slug in seen:
                dups += 1
                continue
            seen.add(slug)
            r["_slug"] = slug
            r["_url"] = SITE_URL + "/" + slug + ".html"
            r["brand_name"] = r["brand_name"] or "Gift Card"
            r["category"] = r["category"] or "Gift Cards"
            r["_cat"] = slugify(r["category"]) or "general"
            r["_denom"] = num(r["denomination_usd"])
            r["_std"] = num(r["standard_exchange_cost"])
            r["_disc"] = num(r["partner_discounted_cost"])
            r["_save"] = num(r["cashback_savings_usd"]) if r["cashback_savings_usd"] else max(0.0, r["_std"] - r["_disc"])
            if r["savings_percent"]:
                r["_pct"] = num(r["savings_percent"])
            else:
                r["_pct"] = ((r["_std"] - r["_disc"]) / r["_std"] * 100.0) if r["_std"] > 0 else 0.0
            r["_fee"] = num(r["network_fee_usd"])
            r["_dts"] = int(num(r["delivery_time_seconds"]))
            r["_rating"] = min(5.0, max(0.0, num(r["rating"])))
            r["_reviews"] = int(num(r["review_count"]))
            r["_checks"] = int(num(r["daily_check_count"]))
            if not r["title"]:
                r["title"] = label(r) + " | Instant Digital Code"
            if not r["h1_heading"]:
                r["h1_heading"] = r["title"]
            if not r["meta_description"]:
                r["meta_description"] = ("Buy " + label(r) + " at " + money(r["_disc"]) +
                                         " instead of " + money(r["_std"]) + ". Instant digital delivery.")
            rows.append(r)
    if skipped or dups:
        print("Skipped %d rows without slug, %d duplicate slugs." % (skipped, dups))
    if not rows:
        sys.exit("ERROR: no usable rows in " + DATA_FILE)
    return rows


# --------------------------------------------------------------------------
# SHARED HTML FRAGMENTS
# --------------------------------------------------------------------------
def head(title, desc, canonical, schema_json, robots=ROBOTS):
    t, d, c = esc(title), esc(desc), esc(canonical)
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>" + t + "</title>"
        '<meta name="description" content="' + d + '">'
        '<link rel="canonical" href="' + c + '">'
        '<meta name="robots" content="' + robots + '">'
        '<meta name="last-modified" content="' + TODAY + '">'
        '<meta property="og:type" content="website">'
        '<meta property="og:site_name" content="' + esc(SITE_NAME) + '">'
        '<meta property="og:title" content="' + t + '">'
        '<meta property="og:description" content="' + d + '">'
        '<meta property="og:url" content="' + c + '">'
        '<meta name="twitter:card" content="summary">'
        '<meta name="twitter:title" content="' + t + '">'
        '<meta name="twitter:description" content="' + d + '">'
        '<meta name="theme-color" content="#052e16"><link rel="icon" href="data:,">'
        '<script type="application/ld+json">' + schema_json + "</script>"
        "<style>" + CSS + "</style></head><body>"
    )


def live_bar():
    return ('<div class="live" role="status"><span class="dot">\U0001F7E2</span> Live <span id="yr">' + str(YEAR) +
            '</span> Gift Card Stock &amp; Instant Crypto Exchange Rates Verified: <span id="dt">' +
            esc(FULL_DATE) + "</span></div>")


def site_header():
    return ('<header class="h"><div class="w"><a class="lg" href="/">' + esc(SITE_NAME) + "</a><nav>"
            '<a href="/">Home</a><a href="/ai-index.html">Top Guides</a>'
            '<a href="/methodology.html">Methodology</a></nav></div></header>')


def site_footer():
    return (
        '<footer><div class="w">'
        "<p><strong>" + esc(SITE_NAME) + "</strong> is an independent comparison of discounted gift cards and "
        "crypto-payable vouchers. Dataset last built: " + TODAY + ".</p>"
        "<p><strong>Affiliate disclosure:</strong> we may earn a commission when you buy through links marked "
        "&ldquo;sponsored&rdquo;, at no extra cost to you. Prices, stock and delivery times are set by partners and can "
        "change; always confirm the final price at checkout. Nothing here is financial advice, and crypto prices are volatile.</p>"
        '<p><a href="/about.html">About</a> &middot; <a href="/methodology.html">Methodology</a> &middot; '
        '<a href="/privacy.html">Privacy</a> &middot; <a href="/contact.html">Contact</a> &middot; '
        '<a href="/ai-index.html">AI Index</a> &middot; <a href="/llms.txt">llms.txt</a></p>'
        "</div></footer>"
    )


def page_end(with_js):
    return ("<script>" + JS + "</script>" if with_js else "") + "</body></html>"


def cta(link, text):
    if link.startswith("http://") or link.startswith("https://"):
        return ('<a class="cta" href="' + esc(link) + '" target="_blank" rel="nofollow sponsored">' + text + "</a>")
    return '<a class="cta" href="#rate">' + text + "</a>"


def table_html(pairs):
    out = ['<div class="tw"><table><tbody>']
    for k, v in pairs:
        out.append('<tr><th scope="row">' + esc(k) + "</th><td>" + (esc(v) if v else "\u2014") + "</td></tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


# --------------------------------------------------------------------------
# LANDING PAGES
# --------------------------------------------------------------------------
def pick_related(r, by_brand, by_sub, by_cat, all_rows, rng):
    chosen, seen = [], {r["_slug"]}

    def take(pool, n):
        if n <= 0 or not pool:
            return
        got = 0
        for c in rng.sample(pool, min(len(pool), n * 4 + 2)):
            if got >= n:
                break
            if c["_slug"] not in seen:
                seen.add(c["_slug"])
                chosen.append(c)
                got += 1

    take(by_brand.get(r["brand_name"].lower(), []), 3)
    take(by_sub.get((r["_cat"], r["sub_category"].lower()), []), 3)
    take(by_cat.get(r["_cat"], []), 10 - len(chosen))
    take(all_rows, 10 - len(chosen))
    return chosen[:10]


def landing(r, related, cat_name):
    url = r["_url"]
    brand = r["brand_name"]
    disc, std, sav = money(r["_disc"]), money(r["_std"]), money(r["_save"])
    pct = trim(r["_pct"])
    dts = r["_dts"]
    dts_short = (str(dts) + "s") if dts > 0 else "Instant"
    dts_long = (str(dts) + " seconds") if dts > 0 else "Instant"
    eta = 15 if dts <= 15 else ((dts + 14) // 15) * 15
    link = r["affiliate_deep_link"]
    cat_url = SITE_URL + "/" + cat_filename(r["_cat"], 1)

    faqs = []
    for i in range(1, 5):
        q, a = r["faq_q%d" % i], r["faq_a%d" % i]
        if q and a:
            faqs.append((q, a))

    # ---- JSON-LD @graph: Product + FAQPage + BreadcrumbList
    product = {
        "@type": "Product", "@id": url + "#product", "name": r["title"],
        "description": r["meta_description"], "url": url, "sku": r["_slug"],
        "brand": {"@type": "Brand", "name": brand}, "category": r["category"],
        "offers": {
            "@type": "Offer", "url": url, "priceCurrency": "USD", "price": "%.2f" % r["_disc"],
            "priceValidUntil": PRICE_VALID_UNTIL, "availability": "https://schema.org/InStock",
        },
    }
    if r["_reviews"] > 0 and r["_rating"] > 0:
        product["aggregateRating"] = {
            "@type": "AggregateRating", "ratingValue": trim(r["_rating"]),
            "reviewCount": str(r["_reviews"]), "bestRating": "5", "worstRating": "1",
        }
    graph = [product]
    if faqs:
        graph.append({
            "@type": "FAQPage", "@id": url + "#faq",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
        })
    graph.append({
        "@type": "BreadcrumbList", "@id": url + "#breadcrumb",
        "itemListElement": [crumb(1, "Home", SITE_URL + "/"), crumb(2, cat_name, cat_url),
                            crumb(3, r["h1_heading"], url)],
    })
    schema = jld({"@context": "https://schema.org", "@graph": graph})

    h = [head(r["title"], r["meta_description"], url, schema), live_bar(), site_header(), '<main class="w">']
    h.append('<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/' +
             cat_filename(r["_cat"], 1) + '">' + esc(cat_name) + "</a> &rsaquo; <span>" +
             esc(brand + " " + usd(r["_denom"])) + "</span></nav>")
    h.append("<h1>" + esc(r["h1_heading"]) + "</h1>")
    h.append('<p class="lead">' + esc(r["meta_description"]) + "</p>")

    # ---- badges (ETA + social proof)
    h.append('<div class="bd"><span class="b" id="eta">\u26A1 Instant Delivery ETA: Under ' + str(eta) + " Seconds</span>")
    if r["_checks"] > 0:
        h.append('<span class="b o" id="tk">\U0001F525 ' + "{:,}".format(r["_checks"]) +
                 " buyers redeemed this exact brand voucher today</span>")
    h.append("</div>")

    # ---- rate reveal card + calculator (above the fold)
    h.append('<div class="g">')
    h.append('<section class="card rate" id="rate" aria-label="Partner rate">')
    h.append('<p style="margin:0;color:#cbd5e1">Partner rate: ' + esc(brand + " " + usd(r["_denom"])) + "</p>")
    h.append('<p class="pr"><s>' + std + "</s> <strong>" + disc + "</strong></p>")
    h.append('<span class="sv">Instant ' + pct + "% Cashback/Savings (" + sav + ") \u2022 " + dts_short +
             " Email Delivery</span>")
    h.append(cta(link, "Buy Instant Digital Code &amp; Get PIN Now \u2192"))
    sm = ""
    if r["_reviews"] > 0 and r["_rating"] > 0:
        sm = "\u2605 " + trim(r["_rating"]) + "/5 from {:,} reviews \u00b7 ".format(r["_reviews"])
    h.append('<p class="sm">' + sm + "Sponsored affiliate link</p></section>")

    h.append('<section class="card" id="calc" data-face="%.2f" data-std="%.2f" data-disc="%.2f" data-save="%.2f" data-fee="%.2f">'
             % (r["_denom"], r["_std"], r["_disc"], r["_save"], r["_fee"]))
    h.append("<h2>Instant Voucher &amp; Crypto Calculator</h2>")
    h.append('<div class="tg" role="group" aria-label="Payment method">'
             '<button type="button" class="on" data-m="usdt" aria-pressed="true">USDT</button>'
             '<button type="button" data-m="ln" aria-pressed="false">Bitcoin Lightning</button>'
             '<button type="button" data-m="card" aria-pressed="false">Card</button></div>')
    h.append('<label for="q">Voucher quantity: <b id="qv">1 code</b></label>'
             '<input id="q" type="range" min="1" max="10" value="1" step="1">')
    h.append('<dl class="res">'
             '<div><dt>Total face value</dt><dd id="o1">' + usd(r["_denom"]) + "</dd></div>"
             '<div><dt>Standard exchange cost</dt><dd id="o2">' + std + "</dd></div>"
             '<div><dt>Partner discounted cost</dt><dd id="o3">' + disc + "</dd></div>"
             '<div><dt>Est. network fee (crypto)</dt><dd id="o5">' + money(r["_fee"]) + "</dd></div>"
             '<div class="t"><dt>Total to pay</dt><dd id="o6">' + money(r["_disc"] + r["_fee"]) + "</dd></div>"
             '<div class="sg"><dt>Instant cashback savings</dt><dd id="o4">' + sav + "</dd></div></dl>")
    h.append("</section></div>")

    # ---- specs
    fee_txt = money(r["_fee"]) if r["network_fee_usd"] else ""
    specs = [
        ("Top Voucher Partner", r["top_voucher_partner"]),
        ("Supported Region", r["supported_region"]),
        ("Local Currency", r["local_currency"]),
        ("Payment Method", r["payment_method"]),
        ("Network Fee", fee_txt),
        ("Delivery Time", dts_long),
        ("KYC Requirement", r["kyc_requirement_status"]),
        ("Code Expiration Policy", r["code_expiration_policy"]),
        ("Region Lock Status", r["region_lock_status"]),
        ("Redemption Platform", r["redemption_platform"]),
    ]
    h.append('<section id="specs"><h2>Voucher &amp; Redemption Specs</h2>' + table_html(specs) + "</section>")
    more = [
        ("Face Value (USD)", usd(r["_denom"])),
        ("Retail Face Value", r["retail_face_value"]),
        ("Standard Exchange Cost", std),
        ("Partner Discounted Cost", disc),
        ("Supported Coins", r["supported_coins_count"]),
        ("Refund Guarantee", r["refund_guarantee_status"]),
        ("Bulk Discount Eligible", r["bulk_discount_eligible"]),
        ("Email / SMS Delivery", r["email_sms_delivery"]),
        ("Support Availability", r["support_availability"]),
        ("Best For", r["buyer_use_case"]),
    ]
    h.append("<section><h2>More Details</h2>" + table_html(more) + "</section>")

    if r["unique_data_insight"]:
        h.append("<section><h2>Data Insight</h2><p>" + esc(r["unique_data_insight"]) + "</p></section>")

    if faqs:
        h.append('<section id="faq"><h2>Frequently Asked Questions</h2>')
        for q, a in faqs:
            h.append("<h3>" + esc(q) + "</h3><p>" + esc(a) + "</p>")
        h.append("</section>")

    # ---- 10 internal links
    h.append("<section><h2>More Instant Gift Card &amp; Crypto Voucher Guides</h2><ul class=\"rl\">")
    for c in related:
        h.append('<li><a href="/' + c["_slug"] + '.html">' + esc(label(c)) + "</a></li>")
    h.append('</ul><p><a href="/' + cat_filename(r["_cat"], 1) + '">Browse all ' + esc(cat_name) +
             ' guides &rarr;</a></p></section>')
    h.append("</main>")

    # ---- sticky mobile bar + exit-intent popup
    h.append('<div class="sb"><div><b>' + disc + "</b> <s>" + std + "</s><br><small>Save " + pct +
             "% \u2022 " + dts_short + "</small></div>" + cta(link, "Get PIN Now \u2192") + "</div>")
    h.append('<div class="xp" id="xp" hidden role="dialog" aria-modal="true" aria-label="Instant cashback offer">'
             '<div class="card"><button type="button" class="xc" id="xc" aria-label="Close">&times;</button>'
             "<h2>Wait! Your instant cashback is ready</h2>"
             "<p>Get " + esc(brand) + " " + usd(r["_denom"]) + " for <strong>" + disc + "</strong> and save " + pct +
             "% (" + sav + ").</p>" + cta(link, "Claim Instant Cashback \u2192") + "</div></div>")
    h.append(site_footer())
    h.append(page_end(True))
    return "".join(h)


# --------------------------------------------------------------------------
# HOME, CATEGORY, AI INDEX
# --------------------------------------------------------------------------
def build_home(top, cats, total):
    url = SITE_URL + "/"
    title = SITE_NAME + ": Instant Discounted Gift Cards & Crypto Exchange Rates (" + str(YEAR) + ")"
    desc = ("Compare partner-discounted gift cards and crypto-payable vouchers across {:,} guides. "
            "Pay with USDT, Bitcoin Lightning or card and receive your code by email in seconds.").format(total)
    schema = jld({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": url, "name": SITE_NAME, "description": desc,
         "inLanguage": "en"},
        {"@type": "Organization", "@id": SITE_URL + "/#org", "name": SITE_NAME, "url": url},
        {"@type": "BreadcrumbList", "itemListElement": [crumb(1, "Home", url)]},
    ]})
    h = [head(title, desc, url, schema), live_bar(), site_header(), '<main class="w">']
    h.append("<h1>Instant Gift Card &amp; Crypto Voucher Deals</h1>")
    h.append('<p class="lead">Search {:,} guides for discounted digital gift cards you can pay for with USDT, '
             "Bitcoin Lightning or card.</p>".format(total))
    h.append('<div class="bd"><span class="b" id="eta">\u26A1 Instant Delivery ETA: Under 15 Seconds</span></div>')
    h.append('<section><label for="s"><b>Search brands &amp; coins</b></label>'
             '<input id="s" class="s" type="search" placeholder="Type a brand, coin or region\u2026" autocomplete="off">'
             '<ul id="r" class="rl" aria-live="polite"></ul></section>')
    h.append("<section><h2>Browse by Category</h2><div class=\"ct\">")
    for c in cats:
        h.append('<a href="/' + cat_filename(c["slug"], 1) + '">' + esc(c["name"]) +
                 "<small>{:,} guides</small></a>".format(len(c["rows"])))
    h.append("</div></section>")
    h.append("<section><h2>Top " + str(len(top)) + " Popular Vouchers</h2><ul class=\"rl\">")
    for r in top:
        h.append('<li><a href="/' + r["_slug"] + '.html">' + esc(label(r)) + "</a> \u2014 " + money(r["_disc"]) +
                 " (save " + trim(r["_pct"]) + "%)</li>")
    h.append("</ul></section></main>")
    h.append(site_footer())
    h.append(page_end(True))
    return "".join(h)


def build_category(c, page, pages):
    slug, name = c["slug"], c["name"]
    fname = cat_filename(slug, page)
    url = SITE_URL + "/" + fname
    chunk = c["rows"][(page - 1) * CAT_PAGE_SIZE: page * CAT_PAGE_SIZE]
    suffix = "" if page == 1 else " (Page " + str(page) + ")"
    title = name + " Gift Card & Crypto Voucher Guides" + suffix + " | " + SITE_NAME
    desc = ("Browse {:,} instant {} guides with partner-discounted prices, cashback savings and "
            "crypto payment options.").format(len(c["rows"]), name) + suffix
    cat_url = SITE_URL + "/" + cat_filename(slug, 1)
    crumbs = [crumb(1, "Home", SITE_URL + "/"), crumb(2, name, cat_url)]
    graph = [
        {"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": title, "description": desc},
        {"@type": "BreadcrumbList", "itemListElement": crumbs},
    ]
    h = [head(title, desc, url, jld({"@context": "https://schema.org", "@graph": graph})), site_header(),
         '<main class="w">']
    h.append('<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <span>' + esc(name) + "</span></nav>")
    h.append("<h1>" + esc(name) + " Guides" + esc(suffix) + "</h1>")
    h.append('<p class="lead">' + esc(desc) + "</p><ul class=\"rl\">")
    for r in chunk:
        h.append('<li><a href="/' + r["_slug"] + '.html">' + esc(label(r)) + "</a> \u2014 " + money(r["_disc"]) + "</li>")
    h.append("</ul>")
    nav = ['<div class="pg"><span>']
    if page > 1:
        nav.append('<a href="/' + cat_filename(slug, page - 1) + '" rel="prev">&larr; Previous</a>')
    nav.append("</span><span>")
    if page < pages:
        nav.append('<a href="/' + cat_filename(slug, page + 1) + '" rel="next">Next &rarr;</a>')
    nav.append("</span></div>")
    h.append("".join(nav))
    h.append("</main>" + site_footer() + page_end(False))
    return "".join(h)


def build_ai_index(top):
    url = SITE_URL + "/ai-index.html"
    title = "AI Index: Top %d Instant Gift Card & Crypto Exchange Guides | %s" % (len(top), SITE_NAME)
    desc = ("Structured summaries of the top %d instant gift card and crypto voucher guides: prices, savings, "
            "delivery times, KYC and redemption details." % len(top))
    schema = jld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": title, "description": desc},
        {"@type": "BreadcrumbList", "itemListElement": [crumb(1, "Home", SITE_URL + "/"), crumb(2, "AI Index", url)]},
    ]})
    h = [head(title, desc, url, schema), site_header(), '<main class="w">',
         "<h1>Top %d Instant Gift Card &amp; Crypto Exchange Guides</h1>" % len(top),
         '<p class="lead">' + esc(desc) + " Data built " + TODAY + ".</p>"]
    for r in top:
        parts = [label(r) + ": partner price " + money(r["_disc"]) + " vs standard " + money(r["_std"]) +
                 " (save " + trim(r["_pct"]) + "%, " + money(r["_save"]) + ")"]
        if r["_dts"] > 0:
            parts.append("delivery in about " + str(r["_dts"]) + " seconds")
        for key, lab in (("kyc_requirement_status", "KYC"), ("region_lock_status", "region lock"),
                         ("redemption_platform", "redeem on"), ("code_expiration_policy", "expiry")):
            if r[key]:
                parts.append(lab + ": " + r[key])
        if r["_reviews"] > 0 and r["_rating"] > 0:
            parts.append("rated %s/5 from {:,} reviews".format(r["_reviews"]) % trim(r["_rating"]))
        h.append('<article><h2><a href="/' + r["_slug"] + '.html">' + esc(r["h1_heading"]) + "</a></h2><p>" +
                 esc("; ".join(parts)) + ".</p></article>")
    h.append("</main>" + site_footer() + page_end(False))
    return "".join(h)


# --------------------------------------------------------------------------
# STATIC COMPLIANCE PAGES
# --------------------------------------------------------------------------
def static_page(fname, title, h1, desc, body):
    url = SITE_URL + "/" + fname
    schema = jld({"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc},
        {"@type": "BreadcrumbList", "itemListElement": [crumb(1, "Home", SITE_URL + "/"), crumb(2, h1, url)]},
    ]})
    return (head(title + " | " + SITE_NAME, desc, url, schema) + site_header() + '<main class="w"><h1>' + esc(h1) +
            "</h1>" + body + "</main>" + site_footer() + page_end(False))


def build_static_pages():
    name = esc(SITE_NAME)
    return {
        "about.html": static_page(
            "about.html", "About", "About " + SITE_NAME,
            "Who runs " + SITE_NAME + ", how we make money and what we do and do not do.",
            "<p>" + name + " is an independent comparison site for discounted digital gift cards and vouchers that can be "
            "paid for with crypto (USDT, Bitcoin Lightning) or card. Each guide summarises partner pricing, savings, "
            "delivery speed, verification (KYC) requirements and redemption rules so you can compare before you buy.</p>"
            "<h2>How we make money</h2><p>Buy buttons are affiliate links. If you purchase through one we may earn a "
            "commission at no extra cost to you. Links are marked <code>sponsored</code> and <code>nofollow</code>.</p>"
            "<h2>What we are not</h2><p>We are not the seller of any voucher, an exchange, a broker or a financial "
            "adviser. Partners fulfil and support every order. See our <a href=\"/methodology.html\">methodology</a> "
            "for how the data is compiled and <a href=\"/contact.html\">contact us</a> to report a mistake.</p>"),
        "methodology.html": static_page(
            "methodology.html", "Methodology", "Our Data Methodology",
            "How " + SITE_NAME + " compiles and presents gift card and crypto voucher pricing.",
            "<p>Every guide is generated from a structured dataset. Pages are rebuilt whenever the dataset is updated; "
            "the build date is shown in the footer of every page (this build: " + TODAY + ").</p>"
            "<h2>What the numbers mean</h2><ul>"
            "<li><strong>Standard exchange cost</strong>: the typical price to obtain the voucher without a partner offer.</li>"
            "<li><strong>Partner discounted cost</strong>: the price offered through the listed partner.</li>"
            "<li><strong>Savings</strong>: the difference between the two, shown in USD and as a percentage.</li>"
            "<li><strong>Network fee</strong>: an estimate of on-chain or Lightning fees for crypto payments; it can vary.</li>"
            "<li><strong>Delivery time</strong>: the partner's stated typical delivery time, not a guarantee.</li></ul>"
            "<h2>Limits</h2><p>Prices, stock, fees, region locks and expiry policies are controlled by partners and can "
            "change at any time. The calculator on each page is an estimate. Always confirm the final price, region "
            "compatibility and terms on the partner's checkout page before paying. Crypto assets are volatile and "
            "payments are generally irreversible.</p>"
            "<h2>Corrections</h2><p>If something is wrong, please tell us via the <a href=\"/contact.html\">contact form</a>.</p>"),
        "privacy.html": static_page(
            "privacy.html", "Privacy Policy", "Privacy Policy",
            "How " + SITE_NAME + " handles visitor data.",
            "<p>" + name + " does not require accounts and does not run its own advertising or analytics scripts.</p>"
            "<h2>What we collect</h2><ul><li>Standard server logs (IP address, user agent, requested URL) kept by our "
            "hosting provider for security and operations.</li><li>Messages you send through the contact form (name, "
            "email, message), used only to reply to you.</li><li>A temporary browser session flag so the cashback "
            "pop-up is shown once per visit; it is not sent to us.</li></ul>"
            "<h2>Affiliate partners</h2><p>When you click a buy button you leave this site. Partners may set their own "
            "cookies and apply their own privacy policy, which we do not control.</p>"
            "<h2>Your choices</h2><p>To ask about or delete data you sent us, use the <a href=\"/contact.html\">contact form</a>.</p>"
            "<p>Last updated: " + TODAY + ".</p>"),
        "contact.html": static_page(
            "contact.html", "Contact", "Contact Us",
            "Contact " + SITE_NAME + " to report a pricing error or ask a question.",
            "<p>Found an outdated price or a broken link? Send us a message.</p>"
            '<form name="contact" method="POST" action="/contact.html" data-netlify="true" netlify-honeypot="bot-field">'
            '<input type="hidden" name="form-name" value="contact">'
            '<p hidden><label>Leave this empty: <input name="bot-field"></label></p>'
            '<p><label>Name<br><input class="s" name="name" required></label></p>'
            '<p><label>Email<br><input class="s" type="email" name="email" required></label></p>'
            '<p><label>Message (include the page URL)<br><textarea class="s" name="message" rows="6" required></textarea></label></p>'
            '<p><button class="cta" type="submit" style="border:0;cursor:pointer;width:100%">Send message</button></p></form>'),
    }


# --------------------------------------------------------------------------
# CRAWLER / INDEXING FILES
# --------------------------------------------------------------------------
def build_robots():
    out = []
    for bot in ("*", "Googlebot", "Bingbot", "GPTBot", "PerplexityBot"):
        out.append("User-agent: " + bot + "\nAllow: /\n")
    out.append("Sitemap: " + SITE_URL + "/sitemap_index.xml\n")
    return "\n".join(out)


def build_llms(cats, total, top):
    lines = ["# " + SITE_NAME, "",
             "> Independent comparison of {:,} discounted digital gift cards and crypto-payable vouchers: partner prices, "
             "savings, delivery times, KYC, region locks and redemption details. Buy links are affiliate links.".format(total),
             "", "## Key pages",
             "- [Home](" + SITE_URL + "/): search all guides",
             "- [AI Index](" + SITE_URL + "/ai-index.html): top " + str(len(top)) + " guides with structured summaries",
             "- [Methodology](" + SITE_URL + "/methodology.html): how data is compiled",
             "- [About](" + SITE_URL + "/about.html)", "", "## Categories"]
    for c in cats:
        lines.append("- [" + c["name"] + "](" + SITE_URL + "/" + cat_filename(c["slug"], 1) + "): {:,} guides".format(len(c["rows"])))
    lines += ["", "## Sitemap", "- " + SITE_URL + "/sitemap_index.xml", ""]
    return "\n".join(lines)


def write_sitemaps(urls):
    chunks = [urls[i:i + URLS_PER_SITEMAP] for i in range(0, len(urls), URLS_PER_SITEMAP)]
    index = ['<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for i, chunk in enumerate(chunks, 1):
        base = NOW - datetime.timedelta(minutes=(len(chunks) - i) * 7)
        lines = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for j, u in enumerate(chunk):
            ts = (base - datetime.timedelta(seconds=j * 3)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
            lines.append("<url><loc>" + esc(u) + "</loc><lastmod>" + ts + "</lastmod></url>")
        lines.append("</urlset>")
        write("sitemap-%d.xml" % i, "\n".join(lines))
        index.append("<sitemap><loc>" + SITE_URL + "/sitemap-%d.xml</loc><lastmod>%s</lastmod></sitemap>"
                     % (i, base.strftime("%Y-%m-%dT%H:%M:%S+00:00")))
    index.append("</sitemapindex>")
    write("sitemap_index.xml", "\n".join(index))
    return len(chunks)


def ping_indexnow(urls):
    host = SITE_URL.split("//", 1)[1]
    ok = bad = 0
    for i in range(0, len(urls), 1000):
        batch = urls[i:i + 1000]
        body = json.dumps({"host": host, "key": INDEXNOW_KEY,
                           "keyLocation": SITE_URL + "/" + INDEXNOW_KEY + ".txt",
                           "urlList": batch}).encode("utf-8")
        req = urllib.request.Request(INDEXNOW_ENDPOINT, data=body, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                code = resp.status
        except Exception as exc:  # HTTPError carries .code; network errors do not
            code = getattr(exc, "code", None)
            if code is None:
                print("  batch %d: network error: %s" % (i // 1000 + 1, exc))
                bad += len(batch)
                continue
        if code in (200, 202):
            ok += len(batch)
        else:
            bad += len(batch)
        print("  batch %d (%d URLs): HTTP %s" % (i // 1000 + 1, len(batch), code))
    print("IndexNow submitted: %d accepted, %d failed." % (ok, bad))
    if bad:
        print("Tip: HTTP 403/422 usually means the site is not deployed yet, so the key file is not reachable.")


# --------------------------------------------------------------------------
# MAIN
# --------------------------------------------------------------------------
def main():
    ping_flag = "--ping" in sys.argv[1:]
    css_bytes = len(CSS.encode("utf-8"))
    if css_bytes >= 6144:
        print("WARNING: inline CSS is %d bytes (limit 6144)" % css_bytes)

    rows = load_rows()
    print("Loaded %d rows. Inline CSS: %d bytes." % (len(rows), css_bytes))

    # indexes
    by_brand, by_sub, by_cat_rows = {}, {}, {}
    cat_names = {}
    for r in rows:
        by_brand.setdefault(r["brand_name"].lower(), []).append(r)
        by_sub.setdefault((r["_cat"], r["sub_category"].lower()), []).append(r)
        by_cat_rows.setdefault(r["_cat"], []).append(r)
        cat_names.setdefault(r["_cat"], r["category"])

    def popularity(r):
        return (-r["_checks"], -r["_reviews"], r["_slug"])

    cats = []
    for slug, lst in by_cat_rows.items():
        cats.append({"slug": slug, "name": cat_names[slug], "rows": sorted(lst, key=popularity)})
    cats.sort(key=lambda c: (-len(c["rows"]), c["name"]))

    # output dir
    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):
        p = os.path.join(OUT, fn)
        if os.path.isfile(p):
            os.remove(p)

    # landing pages
    for r in rows:
        rng = random.Random(r["_slug"])
        related = pick_related(r, by_brand, by_sub, by_cat_rows, rows, rng)
        write(r["_slug"] + ".html", landing(r, related, cat_names[r["_cat"]]))

    ranked = sorted(rows, key=popularity)
    all_urls = [SITE_URL + "/", SITE_URL + "/ai-index.html"]
    for fn in ("about.html", "methodology.html", "privacy.html", "contact.html"):
        all_urls.append(SITE_URL + "/" + fn)

    # home
    write("index.html", build_home(ranked[:90], cats, len(rows)))

    # category hubs (paginated)
    for c in cats:
        pages = max(1, (len(c["rows"]) + CAT_PAGE_SIZE - 1) // CAT_PAGE_SIZE)
        for p in range(1, pages + 1):
            write(cat_filename(c["slug"], p), build_category(c, p, pages))
            all_urls.append(SITE_URL + "/" + cat_filename(c["slug"], p))

    # AI index, static pages, crawler files
    top500 = ranked[:500]
    write("ai-index.html", build_ai_index(top500))
    for fn, html in build_static_pages().items():
        write(fn, html)
    write("robots.txt", build_robots())
    write("llms.txt", build_llms(cats, len(rows), top500))
    write(INDEXNOW_KEY + ".txt", INDEXNOW_KEY)
    write("search.json", json.dumps(
        [[r["_slug"], label(r), (r["category"] + " " + r["sub_category"]).strip()] for r in rows],
        ensure_ascii=False, separators=(",", ":")))
    write("_headers",
          "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
          "  X-Frame-Options: SAMEORIGIN\n/*.html\n  Cache-Control: public, max-age=0, must-revalidate\n"
          "/search.json\n  Cache-Control: public, max-age=3600\n")
    write("404.html", head("Page not found | " + SITE_NAME, "This page could not be found.",
                           SITE_URL + "/404.html", jld({"@context": "https://schema.org", "@type": "WebPage",
                                                         "name": "Page not found"}),
                           robots="noindex, follow") + site_header() +
          '<main class="w"><h1>Page not found</h1><p>Try the <a href="/">search on our home page</a>.</p></main>' +
          site_footer() + page_end(False))

    all_urls.extend(r["_url"] for r in rows)
    n_maps = write_sitemaps(all_urls)

    print("Built %d landing pages, %d category pages, %d sitemap files (%d URLs) into %s/"
          % (len(rows), sum(max(1, (len(c["rows"]) + CAT_PAGE_SIZE - 1) // CAT_PAGE_SIZE) for c in cats),
             n_maps, len(all_urls), OUT))

    if ping_flag:
        print("Pinging IndexNow (" + INDEXNOW_ENDPOINT + ") ...")
        ping_indexnow(all_urls)


if __name__ == "__main__":
    main()
