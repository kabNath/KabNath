from pathlib import Path
from html import escape
import base64,json,zipfile
from PIL import Image
ROOT=Path(__file__).parent
p=ROOT/'assets/profile/projects'
entries=json.loads((ROOT/'descriptions.json').read_text())
hero=json.loads((ROOT/'hero-description.json').read_text())
manifest=json.loads((p/'motion-manifest.json').read_text())
hero_manifest=json.loads((p.parent/'hero-manifest.json').read_text())
assert len(hero_manifest)==2 and all(x['frames']==54 and x['distinct']==x['frames'] for x in hero_manifest)
hero_frames=hero_manifest[0]['frames']
assert len(manifest)==22 and all(x['frames']==48 and x['distinct']==48 for x in manifest)
assets={}
for e in [hero]+entries:
    k=e['key']
    assets[k]={}
    for theme in ('dark','light'):
        for motion in ('anim','still'):
            f=k+('-anim' if motion=='anim' else '')+('-light' if theme=='light' else '')+'.webp'
            file=(p.parent if k=='hero' else p)/f
            with Image.open(file) as im:
                assert im.size==((1200,315) if k=='hero' else (960,560)) and im.is_animated==(motion=='anim')
                if motion=='anim':assert im.n_frames==(hero_frames if k=='hero' else 48)
            assets[k][theme+'-'+motion]={'src':'data:image/webp;base64,'+base64.b64encode(file.read_bytes()).decode(),'file':f,'path':file.relative_to(ROOT).as_posix()}
html='''<!doctype html>
<html lang="fr" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KabNath — Aperçu des animations de projets</title>
<style>
:root{color-scheme:dark;--bg:#0c1422;--fg:#f0f5fa;--muted:#a7b8ce;--line:#293a4d;--card:#122033;--accent:#75e0da}
html[data-theme=light]{color-scheme:light;--bg:#f4f6f9;--fg:#142231;--muted:#526579;--line:#d1dce5;--card:#fff;--accent:#117d80}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,sans-serif}
main{max-width:1120px;margin:0 auto;padding:42px 24px 64px}
h1{font-size:clamp(28px,4vw,45px);line-height:1.13;letter-spacing:-.035em;margin:8px 0 12px}
header p{color:var(--muted);max-width:790px;margin:12px 0 24px}
.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:12px 0 24px;border-bottom:1px solid var(--line)}
button{border:1px solid var(--line);background:var(--card);color:var(--fg);font:inherit;border-radius:8px;padding:7px 14px;cursor:pointer}
button[aria-pressed=true]{border-color:var(--accent);color:var(--accent);font-weight:700}
h2{font-size:20px;letter-spacing:-.015em;margin:28px 0 12px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
article{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card)}
.cover{display:block;width:100%;aspect-ratio:12/7;object-fit:contain}
.hero-cover{aspect-ratio:1200/315;width:680px;max-width:100%;margin-inline:auto}
.hero-panel{margin-top:18px;border:0;border-radius:0;background:transparent}
.info{padding:12px 16px 14px}
.info h3{font-size:17px;margin:0 0 5px}
.info p{margin:0 0 8px;color:var(--muted);font-size:14px}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.links{display:flex;gap:16px;flex-wrap:wrap;font-size:13px}
footer{border-top:1px solid var(--line);padding-top:18px;margin-top:32px;color:var(--muted);font-size:13px}
@media(max-width:650px){main{padding:24px 14px 40px}.grid{grid-template-columns:1fr}}
</style></head><body><main>
<header><h1>KabNath — Profil en mouvement.</h1>
<p>Une nouvelle bannière et onze illustrations originales fondées sur les README des projets. Les animations montrent les mécanismes techniques, pas des captures de production ni des résultats expérimentaux simulés. Change de thème ou arrête le mouvement pour examiner chaque image.</p>
<div class="controls"><button id="dark" aria-pressed="true">Sombre</button><button id="light" aria-pressed="false">Clair</button><button id="pause" aria-pressed="false">Pause des animations</button><span id="status" aria-live="polite"></span></div></header>
'''
html+=f'<section><h2>Bannière principale</h2><article class="hero-panel"><img class="cover hero-cover" data-key="hero" alt="{escape(hero["alt"],quote=True)}" width="1200" height="315"><div class="info"><h3>AI Engineer &amp; Researcher</h3><p>{escape(hero["fr"])}</p><div class="links"><a class="download" data-key="hero" download>Enregistrer le WebP affiché</a></div></div></article></section>'
last=None
for e in entries:
    category=e['category'];k=e['key']
    name= {'boussole':'Boussole','vidimus':'Vidimus','spec-conformance-agent':'Spec Conformance Agent','gpu-ai-ran-phy-lab':'GPU AI-RAN PHY Lab','cuda-phy-channel-estimation':'CUDA Channel Estimation','sionna-link-adaptation-drl':'Sionna Link Adaptation','federated-csi-feedback':'Federated CSI Feedback','camoe':'CAMoE','frix':'FRIX','market-regime-engine':'Market Regime Engine','ai-capital':'AI-Capital'}[k]
    if category!=last:
        if last is not None: html+='</div></section>'
        html+=f'<section><h2>{escape(category)}</h2><div class="grid">'
        last=category
    html+=f'<article><img class="cover" data-key="{k}" alt="{escape(e["alt"],quote=True)}" width="960" height="560"><div class="info"><h3>{escape(name)}</h3><p>{escape(e["fr"])}</p><div class="links"><a href="https://github.com/kabNath/{escape(e["repo"])}" target="_blank" rel="noopener noreferrer">Dépôt GitHub</a><a class="download" data-key="{k}" download>Enregistrer le WebP affiché</a></div></div></article>'
html+='</div></section><footer>24 animations et 24 images fixes. Bannière 1200 × 315, centrée (largeur max. 680 px), couvertures 960 × 560, Bannière : rotation continue, sans fondu ; projets : 48 images par boucle. Aucun JavaScript dans les fichiers WebP ni dans le README GitHub prévu. Sources : les onze dépôts liés.</footer></main>'
marker='<script>const assets='
embedded_assets=json.dumps(assets,separators=(',',':'))
html+=marker+embedded_assets+';\n'
html+='''let theme=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';
let paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
function update(){
 document.documentElement.dataset.theme=theme;
 document.querySelectorAll('img.cover').forEach(el=>{const a=assets[el.dataset.key][theme+'-'+(paused?'still':'anim')];el.src=a.src;});
 document.querySelectorAll('a.download').forEach(el=>{const a=assets[el.dataset.key][theme+'-'+(paused?'still':'anim')];el.href=a.src;el.download=a.file;});
 document.getElementById('dark').setAttribute('aria-pressed',String(theme==='dark'));
 document.getElementById('light').setAttribute('aria-pressed',String(theme==='light'));
 const btn=document.getElementById('pause');btn.textContent=paused?'Relancer les animations':'Pause des animations';btn.setAttribute('aria-pressed',String(paused));
 document.getElementById('status').textContent=paused?'Images fixes':'Boucles actives';
}
document.getElementById('dark').onclick=()=>{theme='dark';update()};document.getElementById('light').onclick=()=>{theme='light';update()};document.getElementById('pause').onclick=()=>{paused=!paused;update()};update();
</script></body></html>'''
out=ROOT.parent
(out/'KabNath-animations-apercu.html').write_text(html,encoding='utf-8')
relative_assets={k:{v:{'src':d['path'],'file':d['file']} for v,d in group.items()} for k,group in assets.items()}
(ROOT/'APERCU.html').write_text(html.replace(embedded_assets,json.dumps(relative_assets,separators=(',',':')),1),encoding='utf-8')
with zipfile.ZipFile(out/'KabNath-animations-projets.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in [ROOT/'INSTALL.md',ROOT/'CLAUDE.md',ROOT/'APERCU.html',ROOT/'install_covers.py',ROOT/'descriptions.json',ROOT/'hero-description.json',ROOT/'render_motion.py',ROOT/'render_hero.py',ROOT/'hero-source/wave-backdrop.png',ROOT/'build_package.py',*sorted(p.parent.glob('hero*.webp')),p.parent/'hero-manifest.json',*sorted((ROOT/'fonts').rglob('*')),*sorted(p.glob('*.webp')),p/'motion-manifest.json']:
        if f.is_file():z.write(f,f.relative_to(ROOT))
with zipfile.ZipFile(out/'KabNath-animations-projets.zip') as z:assert z.testzip() is None
print('OK preview + archive')
