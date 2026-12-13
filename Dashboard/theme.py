"""Look and feel: dark finance theme, animated cards and small HTML widgets."""

CORAL, TEAL, GOLD = "#FF7A7A", "#2DD4BF", "#F5B942"

CSS = """<style>
.stApp{background:#0B1220}
section[data-testid="stSidebar"]{background:#0F1828;border-right:1px solid #1F2D47}
.block-container,[data-testid="stMainBlockContainer"]{padding-top:4.2rem;max-width:1500px}
div[data-testid="stMetric"]{background:#121A2B;border:1px solid #1F2D47;border-radius:14px;padding:12px 16px}
button[data-baseweb="tab"]{font-weight:600}
.kpi,.card{background:#121A2B;border:1px solid #1F2D47;border-radius:16px;padding:18px 20px;box-sizing:border-box;animation:rise .6s ease backwards;transition:transform .2s,border-color .2s}
.kpi:hover,.card:hover{transform:translateY(-3px);border-color:#2DD4BF}
.kl{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#93A4BF;font-weight:600}
.kv{font-size:34px;font-weight:700;margin:6px 0 2px;line-height:1.15}
.ks{font-size:13px;color:#93A4BF}
.ct{font-size:15px;font-weight:600;margin-bottom:12px;color:#E6EDF7}
.ins{display:flex;align-items:center;gap:12px;background:#162238;border:1px solid #26344F;border-radius:12px;padding:12px 16px;margin-bottom:16px;font-size:14px;color:#C3D0E6;animation:rise .6s ease backwards}
.ins b{color:#FFFFFF}
.tag{background:#F5B942;color:#0B1220;font-size:11px;font-weight:700;letter-spacing:.06em;padding:4px 8px;border-radius:6px}
.r{display:flex;align-items:center;gap:10px;margin:10px 0;font-size:13px;color:#C3D0E6}
.r b{font-weight:500}
.bar{height:12px;border-radius:6px;background:#1B2A45;flex:1;overflow:hidden}
.bar.t{height:8px;margin-bottom:4px}
.bar i{display:block;height:100%;border-radius:6px;transform-origin:left;animation:grow 1s cubic-bezier(.2,.7,.2,1) backwards}
.val{width:58px;text-align:right;font-weight:600;color:#E6EDF7}
.hm{display:grid;grid-template-columns:110px 1fr 1fr;gap:6px}
.hm div{border-radius:8px;padding:14px 8px;text-align:center;font-size:14px;font-weight:600}
.hm .l{background:none;text-align:left;color:#93A4BF;font-size:13px;font-weight:500;padding:14px 0}
.tip{background:#0F1828;border:1px solid #26344F;border-radius:10px;padding:8px 12px;font-size:14px;color:#E6EDF7}
.tip .s{font-size:11px;color:#93A4BF}
.arc{animation:draw 1.3s ease-out backwards}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes draw{from{stroke-dasharray:0 339.3}}
@media (prefers-reduced-motion:reduce){.kpi,.card,.ins,.bar i,.arc{animation:none}}
</style>"""


def risk_color(rate, base):
    return CORAL if rate >= base * 1.5 else (GOLD if rate > base else TEAL)


def kpi(label, value, sub, color="#E6EDF7", idx=0):
    return (f'<div class="kpi" style="animation-delay:{idx * 0.08:.2f}s"><div class="kl">{label}</div>'
            f'<div class="kv" style="color:{color}">{value}</div><div class="ks">{sub}</div></div>')


def card(title, body, idx=0):
    return f'<div class="card" style="animation-delay:{idx * 0.1:.1f}s"><div class="ct">{title}</div>{body}</div>'


def hbar(label, value, color, text=None, lw=96, scale=1.0):
    w = max(0.0, min(100.0, value * scale))
    t = text if text is not None else f"{value:.1f}%"
    return (f'<div class="r"><b style="width:{lw}px">{label}</b><div class="bar">'
            f'<i style="width:{w:.1f}%;background:{color}"></i></div><span class="val">{t}</span></div>')


def paired(label, a, b, lw=96):
    return (f'<div class="r"><b style="width:{lw}px">{label}</b><div style="flex:1">'
            f'<div class="bar t"><i style="width:{min(a, 100):.1f}%;background:#5B7CB5"></i></div>'
            f'<div class="bar t"><i style="width:{min(b, 100):.1f}%;background:{CORAL}"></i></div></div>'
            f'<span class="val" style="width:84px">{a:.0f}% to {b:.0f}%</span></div>')


def heat_cell(rate, n):
    if n < 100:
        return '<div style="background:#1B2A45;color:#93A4BF;font-weight:500">n &lt; 100</div>'
    bg, fg = ("#134E4A", "#CFFAF2") if rate < 10 else ("#1E3A5F", "#DCEBFF") if rate < 20 else \
             ("#7A5C12", "#FFF3CC") if rate < 35 else ("#9A3412", "#FFE8D9") if rate < 50 else ("#DC2626", "#FFFFFF")
    return f'<div style="background:{bg};color:{fg}">{rate:.1f}%</div>'


def donut(share, caption):
    dash = max(0.0, min(100.0, share)) / 100 * 339.3
    return ('<div style="display:flex;align-items:center;gap:18px">'
            '<svg width="130" height="130" viewBox="0 0 140 140" aria-hidden="true">'
            '<circle cx="70" cy="70" r="54" fill="none" stroke="#1B2A45" stroke-width="16"/>'
            f'<circle class="arc" cx="70" cy="70" r="54" fill="none" stroke="{CORAL}" stroke-width="16" '
            f'stroke-dasharray="{dash:.1f} 339.3" transform="rotate(-90 70 70)" stroke-linecap="round"/>'
            f'<text x="70" y="76" text-anchor="middle" fill="#E6EDF7" font-size="22" font-weight="700">{share:.1f}%</text></svg>'
            f'<div class="ks" style="line-height:1.6">{caption}</div></div>')