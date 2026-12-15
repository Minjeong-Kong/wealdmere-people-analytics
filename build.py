"""Build the offline report and the one-image submission from aggregate CSVs."""
from pathlib import Path
from base64 import b64encode
import pandas as pd
import os
os.chdir(Path(__file__).resolve().parent)
def data(n):
 return pd.read_csv('results/'+n+'.csv', index_col=0)
css=''
for name,f,w in [('Body','b400',400),('Body','b600',600),('Body','b700',700),('Head','h',700)]:
 css+='@font-face{font-family:'+name+';font-weight:'+str(w)+';src:url(data:font/woff2;base64,'+b64encode(Path('fonts/'+f+'.woff2').read_bytes()).decode()+')}'
css+="""
*{box-sizing:border-box}body{margin:0;background:#e8e9e6;color:#171916;font:400 18px/1.26 Body,sans-serif;font-variant-numeric:tabular-nums}
h1,h2,h3,p{margin:0}h1,h2,.big{font:700 51px/1 Head,sans-serif;letter-spacing:-.02em}
h2{font-size:32px;margin-bottom:9px}h3,.cap,button{font:700 15px/1.2 Body,sans-serif;letter-spacing:.055em;text-transform:uppercase}
.cap,h3{color:#866000}h3{margin-bottom:9px}.dark,footer{background:#161916;color:white}.dark .cap,.dark h3,.yellow{color:#ffcb28}
.mute,small{color:#545953;font-size:16px;display:block}.dark .mute,.dark small,footer small{color:#d1d6cf}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:36px}.spread,footer,nav{display:flex;align-items:center;justify-content:space-between;gap:15px}
.row{display:grid;grid-template-columns:34% 1fr 24%;gap:9px;align-items:center;margin:7px 0;font-size:17px}
.row b{text-align:right}.bar{background:#edf0ec;height:12px}.bar i{background:#89948e;display:block;height:100%}.bar i.hi{background:#ffc31a}
svg{display:block;width:100%;overflow:visible}svg text{font:400 15px Body;fill:currentColor}
footer{font-size:14px;padding:13px 40px}b,strong{font-weight:700}
main{height:1350px;display:flex;flex-direction:column;justify-content:space-between;background:white;margin:auto;width:1080px}
main>div,main>header{padding:14px 43px;flex:auto}main h1{font-size:57px;margin:14px 0 9px}
.rule{border-top:1px solid #d5d8d3}.pill{color:#ffce30;background:#161916;padding:5px 10px;display:inline-block;font-weight:700;font-size:15px;margin-bottom:10px}
main .dark .columns{border-top:1px solid #50554e;margin-top:14px;padding-top:12px;grid-template-columns:1.35fr 1fr}
main .big{font-size:57px}.wide{grid-column:1/-1}.accent{border-top:5px solid #ffc31a;background:#f5f6f2}
main .note{font-size:16px;color:#525750;margin-top:10px}main .row{margin:6px 0}
nav,article{max-width:1120px;margin:auto}nav{padding:14px 0;flex-wrap:wrap;gap:4px}
button{border:0;background:transparent;cursor:pointer;padding:12px;color:#363d39}button[aria-selected=true],button:hover{background:#171916;color:#ffcf31}
article{display:none;background:white}article.live{display:block}article header{padding:31px 40px 27px}article h1{margin:16px 0 10px}
article .grid{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#d7dad6}
section{background:white;padding:26px 36px}section p+p,section .mute,section small{margin-top:12px}
section .big{font-size:53px;margin:8px 0;color:#775400}section p{line-height:1.36}
.call{background:#fff2c2;padding:18px 36px;font-weight:600}
table{width:100%;border-collapse:collapse;font-size:16px}td,th{padding:5px 2px;text-align:right;border-bottom:1px solid #e5e7e4}td:first-child,th:first-child{text-align:left}
select{font:inherit;padding:4px;background:white}#detail{font-weight:600;font-size:17px;margin:8px 0}
@media screen and (max-width:780px){article .grid{grid-template-columns:1fr}article h1{font-size:38px}article header,section,.call,footer{padding:20px}nav{justify-content:flex-start;padding:6px}button{font-size:12px;padding:9px}article .row{font-size:15px}footer{flex-wrap:wrap}article .spread{flex-wrap:wrap}article .row{grid-template-columns:36% 1fr 26%}}
@page{size:1120px 1090px;margin:0}
@media print{section{padding:20px 32px}nav,select,#detail,.screen{display:none!important}article,article.live{display:flex;flex-direction:column;min-height:1089px;break-after:page}article:last-of-type{break-after:auto}.grid{flex:1}*{print-color-adjust:exact}}
"""
head='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A reason to join. A reason to stay. | Wealdmere 2027</title><style>'+css+'</style><body>'
foot='<footer><b class="yellow">Synthetic data, DataDNA December 2026 challenge.</b><span>Minjeong Kong &nbsp; / &nbsp; #dataDNA</span></footer>'
def bars(rows,m):
 return ''.join(f'<div class="row"><span>{n}</span><div class="bar"><i class="{("hi" if hi else "")}" style="width:{100*v/m}%"></i></div><b>{txt}</b></div>' for n,v,txt,hi in rows)
labels=['Agency','Job board','Careers site','Social media','Staff referral']
channels=bars([(label,x['mean'],f"{x['mean']:.1%} · {int(x['sum'])}/{int(x['size'])}",label=='Staff referral') for label,(_,x) in zip(labels,data('channels').sort_values('mean',ascending=False).iterrows())],.6).replace('class="row"','class="row" style="grid-template-columns:24% 1fr 35%"')
def trend(dark=False):
 q=data('quarters')
 svg='<svg viewBox="0 0 525 188" role="img" aria-label="Annualised store turnover fell from 39.3% in Q1 2024 to 21.0% in Q3 2026. Comparison sites ended at 23.2%."><rect x="244" y="9" width="43" height="147" fill="#ffc31a" opacity=".16"/>'
 for y in [10,20,30,40,50]:
  a=154-(y-10)*3.35
  svg+=f'<text x="0" y="{a+5}">{y}%</text><path d="M45 {a}H490" stroke="currentColor" opacity=".18"/>'
 for i,s in [(0,'Q1 2024'),(4,'Q1 2025'),(8,'Q1 2026'),(10,'Q3')]:
  svg+=f'<text x="{45+44*i}" y="179" text-anchor="middle">{s}</text>'
 for k,c,d in [('Control','#abb4ad' if dark else '#667069','6 5'),('Store','#ffca20' if dark else '#b27a00','none')]:
  xy=' '.join(f'{45+i*44},{154-(v-10)*3.35}' for i,v in enumerate(q[k]))
  svg+=f'<polyline points="{xy}" fill="none" stroke="{c}" stroke-width="3.5" stroke-dasharray="{d}"/>'
 return svg+'</svg>'
def box(k,title,body):
 return f'<section><h3>{k}</h3><h2>{title}</h2>{body}</section>'
def page(i,title,lead,boxes,action):
 return f'<article class="{("live" if i==1 else "")}"><header class="dark"><div class="cap spread"><span>Wealdmere Group &nbsp; / &nbsp; 2027 People Plan</span><span>0{i} &nbsp; / &nbsp; 05</span></div><h1>{title}</h1><p class="mute">{lead}</p></header><div class="grid">'+''.join(boxes)+'</div><div class="call">'+action+'</div>'+foot+'</article>'
def table(headers,rows):
 return '<table><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in r)+'</tr>' for r in rows)+'</table>'
pages=[page(1,'A reason to join.<br>A reason to stay.','What 33 months of workforce data reveal about recruitment, retention and career progression at Wealdmere.',[
box('01 &nbsp; / &nbsp; Store turnover','Resignations fell in 50 of 60 stores','<div class="big">41.8% → 24.4%</div><p>Annualised voluntary turnover fell by 17.4 percentage points. Two distribution centres and one contact centre saw a 1.5-point decline over the same periods.</p><small>Jan 2024 – Mar 2025 vs Jul 2025 – Sep 2026. The comparison is observational.</small>'),
box('02 &nbsp; / &nbsp; Who leaves','New G1 staff are overrepresented',bars([('Staff-months',21.4,'21%',False),('Resignations',47.4,'47%',True)],50)+'<p>Entry-level staff with less than a year of service accounted for 261 of 551 store resignations after rollout, from 5,790 of 27,068 staff-months.</p><small>G1 is the entry grade in stores. Grade and tenure measured each month.</small>'),
box('03 &nbsp; / &nbsp; Before joining','Show applicants a busy Saturday','<div class="big">55.6% vs 21.4%</div><p>Job-board hires resigned within a year more often than referrals. Test whether showing a sample rota, pay and a busy shift helps applicants decide if the job fits their lives.</p><small>1,407 store hires, Jan 2024 – Sep 2025. Compare adverts within each channel.</small>'),
box('04 &nbsp; / &nbsp; After joining','Discuss growth in the first month','<div class="big">41 of 104</div><p>Career progression was the leading reason among new G1 staff who quit within 120 days. Show the skills required for team leader roles in onboarding and offer practice from month three.</p><small>456 store G1 hires, 1 Jul 2025 – 2 Jun 2026, followed for 120 days.</small>')],'2027 decision &nbsp; / &nbsp; Keep the rota and pay reset. Test a realistic job preview before hiring and a development plan in the first four months.')]
sites=data('stores')
opts=''.join(f'<option value="{i}">{i}</option>' for i in sorted(sites.index))
chart='<svg viewBox="0 0 460 115" role="img" aria-label="Ranked changes in annualised turnover at 60 stores, 50 declines and 10 increases"><path d="M0 25H460" stroke="#424742"/>'
for n,(i,x) in enumerate(sites.iterrows()):
 v=x.change
 chart+=f'<rect x="{n*7.65}" y="{25-max(v,0)}" width="6.1" height="{abs(v)}" fill="{("#527169" if v<0 else "#c68c00")}"><title>{i} · {v:+.1f} pp</title></rect>'
chart+='</svg>'
pages.append(page(2,'Pay and hours account for most of the decline','60 stores compared with two distribution centres and one contact centre. The rollout quarter is shaded and excluded from both periods.',[
box('Annualised voluntary turnover','Store rates began falling before rollout','<div class="spread"><b>Solid · stores</b><small>Dashed · comparison</small></div>'+trend()+'<small>Q1 2024 to Q3 2026. The reset introduced four weeks’ rota notice, guaranteed part-time hours and a pay increase.</small>'),
box('Before and after','The comparison group changed less',table(['Group','Before','After','Change'],[['Stores','41.8%','24.4%','−17.4 pp'],['Comparison','27.3%','25.9%','−1.5 pp'],['Head office¹','13.3%','10.2%','−3.1 pp']])+'<p style="margin-top:12px">The ratio of rate changes was 0.62. That puts the store rate about 38% below the level implied by the comparison trend.</p><small>¹ Shown separately because office roles differ from frontline work. Jan 2024 – Mar 2025 vs Jul 2025 – Sep 2026.</small>'),
box('Store variation &nbsp; / &nbsp; percentage points','50 declines and 10 increases',chart+'<small>Green bars fall below zero. Gold bars rise above it. Changes ranged from −71.9 to +18.9 points.</small><div class="screen">Store &nbsp; <select aria-label="Store code">'+opts+'</select></div><div id="detail"></div><small>ST021 increased from 34.4% to 53.3%. Check staffing and hiring mix before acting on individual ranks.</small>'),
box('Reasons &nbsp; / &nbsp; exits per 100 staff-years','Pay and hours fell, career exits rose',table(['Reason','Before','After'],[['Pay or hours','22.2','6.6'],['Career progression','5.8','7.4'],['Other reasons','13.7','10.4']])+'<p style="margin-top:14px">Pay and hours accounted for roughly 90% of the observed rate decline. Career exits rose from 129 to 167 despite lower overall turnover.</p><small>Each rate uses all store staff-months in its period. Components may differ from totals due to rounding.</small>')],'Keep the store policy. Investigate the ten increases locally before proposing a wider rollout. The data cannot separate pay from scheduling effects.'))
off=data('offers')
pages.append(page(3,'Before joining, what will a shift actually look like?','Store hiring and retention &nbsp; / &nbsp; Each cohort has its own follow-up period. Channel comparisons describe observed groups.',[
box('First-year voluntary exits','Referrals had the lowest rate',channels+'<small>Exits before day 365 / hires, Jan 2024 – Sep 2025. The 34.3-point job board–referral gap may reflect job mix or selection.</small>'),
box('External offers &nbsp; / &nbsp; stores','Referral offers were accepted more often',table(['Source','Accepted / offers','Rate'],[[i,f'{int(x.offers_accepted)} / {int(x.offers)}',f'{x.offers_accepted/x.offers:.1%}'] for i,x in off.iterrows()])+'<small>Other channels combined 1,649/2,088 (79.0%). Filled or offer-accepted requisitions, Jan 2024 – Sep 2026. Open and cancelled cases excluded.</small>'),
box('Time to fill &nbsp; / &nbsp; company','Store Operations took 19 days',bars([(i,x['median'],str(int(x['median']))+' days',i=='Store Operations') for i,x in data('fill').sort_values('median').iterrows()],65)+'<small>Median calendar days for filled or offer-accepted roles, including internal hires, Jan 2024 – Sep 2026. Technology had only 32 cases vs 1,999 in Store Operations.</small>'),
box('Early retention &nbsp; / &nbsp; stores','23% of new G1 hires left by day 120',bars([('Progression',41,'41',True),('Hours',14,'14',False),('Manager',11,'11',False),('Other reasons',38,'38',False)],45)+'<p>104 of 456 resigned. Career progression accounted for 39% of those exits. Across all store grades after rollout, annualised turnover was highest for ages 18–24 (39.2% vs 15.7% at 35–44).</p><small>G1 at hire, 1 Jul 2025 – 2 Jun 2026. Age rates use monthly age bands and are unadjusted.</small>')],'Pilot A &nbsp; / &nbsp; Within each role and channel, randomly show the usual advert or a shift preview. Track 120-day resignations, offer acceptance and time to fill.'))
pages.append(page(4,'After joining, where can staff go next?','Absence covers Jan 2024 – Sep 2026. Pay uses one active workforce snapshot on 30 April 2026. Both analyses are descriptive.',[
box('Sickness absence &nbsp; / &nbsp; lost workdays','Night absence was twice the day rate in distribution centres',bars([('DC night',5.8,'5.80%',True),('DC day',2.78,'2.78%',False),('Contact centre',3.85,'3.85%',False),('Stores',2.34,'2.34%',False),('Head office',1.17,'1.17%',False)],6)+'<small>DC = distribution centre. Across the company, Q1 was highest (3.33%), followed by Q4 (2.87%), Q2 (2.44%) and Q3 (2.28%). Spells assigned to start quarter.</small>'),
box('Median base hourly pay','The gap narrowed within G1',table(['Grade','Women','Men','Gap'],[['All','£13.30','£14.19','6.3%'],['G1','£13.21','£13.22','0.1%'],['G2','£14.30','£14.29','−0.1%'],['G3','£15.20','£15.17','−0.2%'],['G4','£18.07','£18.79','3.8%'],['G5','£23.69','£24.00','1.3%']])+'<small>All grades include G6–G8. Small senior groups omitted from this breakdown. Compare similar roles within G4. Shift premiums excluded.</small>'),
box('Workforce mix','60% of women held G1 roles',bars([('Women in G1',60.3,'897/1,487',True),('Men in G1',37.6,'491/1,306',False),('Women on nights',2.42,'36/1,487',True),('Men on nights',12.94,'169/1,306',False)],65)+'<p>G1 median hourly pay ranged from £13.22 for under a year of service to £13.20 for five years or more. These groups contain different employees.</p><small>Review who applies, who is shortlisted and who moves up. The snapshot cannot identify discrimination or measure raises.</small>'),
box('Store survey &nbsp; / &nbsp; share agreeing','Career confidence barely changed after October 2025',table(['Wave','Hours','Career','Replies'],[['Oct 2024','31.3%','40.8%','995'],['Oct 2025','67.7%','53.0%','1,036'],['Jun 2026','67.5%','53.5%','1,101']])+'<p style="margin-top:10px">Higher career confidence across 55 stores in Oct 2025 correlated with lower turnover over the next 11 months (r = −0.68).</p><small>46 G1-to-team-leader moves were observed in 33 months. Use actual examples in onboarding without promising vacancies.</small>')],'Pilot B &nbsp; / &nbsp; Test skills training from month three in matched stores. Compare career confidence, internal applications and exits. Test night relief cover separately.'))
pages.append(page(5,'How the numbers were calculated','Methods &nbsp; / &nbsp; Nine synthetic tables • 94,223 employee-month records • January 2024 – September 2026',[
box('01 &nbsp; / &nbsp; Workforce model','Count each resignation once','<p>Join monthly rows to location, job, grade and calendar dimensions. Link the employee record for hire date, departure date and reason. Use monthly job and location for historical cuts. Avoid joining surveys, absence spells or requisitions directly to staff rows.</p><p>Count voluntary exits in the termination month, including people absent from the month-end headcount. Sum active month-end flags for staff-months. Annualised turnover = 12 × exits / staff-months. A rate can exceed 100%.</p>'),
box('02 &nbsp; / &nbsp; Policy estimate','Compare proportional changes','<p>Stores recorded 923 exits over 26,493 staff-months before and 551 over 27,068 after. Comparison sites recorded 257 over 11,293 and 244 over 11,325. Divide the store after/before rate ratio by the comparison ratio.</p><p>The ratio is 0.617. Three pre-period placebo splits (Jun, Sep and Dec 2024) were insignificant at 5% under an independent Poisson count model. With only three comparison sites, these tests have limited diagnostic value. Parallel trends remain uncertain.</p>'),
box('03 &nbsp; / &nbsp; Hiring and engagement','Keep cohorts separate','<p>Take the first observed store grade at hire. Use elapsed calendar days from hire to voluntary exit. Retain all eligible hires in each denominator, including other exit types. Measure accepted offers per offer, using the requisition source.</p><p>Survey agreement means 4 or 5 out of 5. Correlate store shares with Nov 2025 – Sep 2026 annualised turnover using Pearson’s r. Retain stores with at least ten replies. Anonymous responses cannot identify individual leavers.</p>'),
box('04 &nbsp; / &nbsp; Pay and absence','Use the relevant denominator','<p>For 2,793 active staff on 30 Apr 2026, divide the difference between men’s and women’s median base hourly pay by the men’s median. This descriptive measure excludes premiums and is separate from statutory reporting.</p><p>Divide total working days lost by total available workdays in the same group. A spell crossing quarters is assigned to its start quarter. Q4 covers two years, the other quarters cover three.</p>')],'Source &nbsp; / &nbsp; Onyx Data · Wealdmere Group People Analytics Challenge. This fictional scenario supports planning exercises only.'))
nav='<nav aria-label="Report sections">'+''.join(f'<button aria-selected="{str(i==0).lower()}" onclick="show({i})">{i+1:02} &nbsp; {n}</button>' for i,n in enumerate(['Overview','Reset','Hiring','Workforce','Methods']))+'<button onclick="print()">Print / PDF</button></nav>'
js="""<script>
function show(i){document.querySelectorAll('article').forEach((a,j)=>a.classList.toggle('live',i===j));document.querySelectorAll('nav button').forEach((a,j)=>a.setAttribute('aria-selected',i===j))}
const sites="""+sites.to_json(orient='index')+""";
const sel=document.querySelector('select');sel.onchange=()=>{let s=sites[sel.value];document.getElementById('detail').textContent=s['Pre-Reset'].toFixed(1)+'% → '+s['Post-Reset'].toFixed(1)+'% ('+s.change.toFixed(1)+' pp)'};sel.onchange()
</script></body></html>"""
Path('index.html').write_text(head+nav+''.join(pages)+js)
