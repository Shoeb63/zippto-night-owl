import duckdb, re
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
p='/usr/share/fonts/truetype/dejavu/DejaVuSans'
pdfmetrics.registerFont(TTFont('D',p+'.ttf')); pdfmetrics.registerFont(TTFont('DB',p+'-Bold.ttf'))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='D',boldItalic='DB')
S=getSampleStyleSheet()
for n in ['Normal','Heading1','Heading2','Bullet']: S[n].fontName='DB' if 'Head' in n else 'D'
S['Normal'].fontSize=9.5; S['Normal'].leading=13; S['Bullet'].fontSize=9.5; S['Bullet'].leading=13
s=[]
H=lambda t,l=2: s.append(Paragraph(t,S[f'Heading{l}']))
P=lambda t: s.append(Paragraph(t,S['Normal']))
B=lambda *t: [s.append(Paragraph(x,S['Bullet'],bulletText='•')) for x in t]
def T(rows): 
    s.append(Table(rows,style=[('FONT',(0,0),(-1,-1),'D',8),('FONT',(0,0),(-1,0),'DB',8),('GRID',(0,0),(-1,-1),.4,colors.grey)],hAlign='LEFT'))

H('CFO memo: should Zippto keep midnight–4 AM delivery?',1)
P('<b>Decision:</b> keep night delivery in Bengaluru and Mumbai on probation, cut Gurugram and Hyderabad from 4 night stores to 2 each, and end the free-delivery waiver. Review after 4 weeks.')
H('Evidence')
B('<b>Nights lose money today:</b> −₹21.52 per order against +₹97.17 by day, about −₹6.3 lakh in 8 weeks. Before the fixed store cost, a night order earns money; the problem is too few orders per store-night (33) to cover ₹2,300.',
  '<b>Free delivery destroys margin:</b> night orders per user rose 14.9%, yet margin per user fell ₹14.19 (95% CI ₹7.96 to ₹20.41). Excluding the allocated store cost it still fell ₹7.47 (CI ₹1.16 to ₹13.77).',
  '<b>The habit claim is weak:</b> the order lift fell from 36.6% in week 1 to 0.0% in week 8. Night conversion did not move significantly.')
H('What the plan is worth (estimate)')
P('At the control group’s order rate and ₹62 margin before store cost, the plan turns about −₹6.3 lakh per 8 weeks into roughly +₹1.4 lakh. Bengaluru is about +₹1,150 per night, Gurugram +₹780, Hyderabad +₹610 and Mumbai about break-even. Removing the waiver alone, with all 16 stores, would still lose money.')
H('Risks and what would change the decision')
B('The estimate assumes the 2 remaining stores keep all demand. Longer distances may raise rider cost and late deliveries: pilot in one city first.',
  'Sensitivity: if each closed store loses 8% of demand and adds ₹5 rider cost per order, Gurugram and Hyderabad still lose money with 2 stores and night delivery there should stop. Run the 2-store pilot first and close if it misses break-even.',
  'The control rate may not hold once users who had free delivery start paying.',
  'Only 8 weeks of data. Long-term retention or later daytime spending could justify a loss; day orders show no significant rise so far (+0.03 per user, p = 0.28).',
  'If store cost can be cut below about ₹1,880 per night (30.4 orders × ₹62), even the current footprint would break even without the waiver.')
s.append(PageBreak())

db=duckdb.connect(); db.execute(open('clean.sql').read())
H('M1. Data quality')
T([['Issue','Rows affected','Fix'],['Test orders (C_TEST_QA, ₹1)','917','Removed'],['Duplicate order rows','3,685','One row per order'],['City spellings and case','102,359 raw rows','Mapped to 4 cities'],['UTC timestamps (legacy_pos)','102,224 raw rows','Added 5h 30m'],['Refunds as negative rows','10,005 after dedup','Linked by order_id'],['Cancelled orders','8,661 after dedup','Excluded']])
P('Counts: 340,249 raw → 339,332 without test rows → 335,647 deduplicated → 316,981 delivered orders.')
H('M2. Unit economics since launch (₹ per order)')
P('Margin = 22% of (GMV − discount) + delivery fee − rider − ₹7 packaging − night store cost. Store cost (₹2,300 × night stores × 56 nights, empty nights included) is spread over each city’s night orders. Refunds are not deducted.')
d=db.execute("""SELECT city, printf('%02d-%02d',hr//4*4,hr//4*4+4) AS band, round(avg(net_rev-rider_cost-packaging-store_cost),1) m FROM fact WHERE post GROUP BY 1,2""").df().pivot(index='band',columns='city',values='m')
T([['Hour (IST)',*d.columns]]+[[i,*r] for i,r in zip(d.index,d.values.tolist())])
H('M4. Experiment: free delivery vs control')
P('Randomised by user: 21,098 free and 20,902 control (sample ratio p = 0.34). City mix and pre-launch orders and GMV are balanced (p = 0.83 and 0.53). Per assigned user, since launch:')
T([['Metric','Control','Free','Difference (95% CI)','p'],['Placed any night order','21.18%','21.53%','+0.35 pts (−0.43 to 1.14)','0.38'],['Night orders','0.650','0.747','+0.097 (0.067 to 0.126)','<0.001'],['All orders','4.071','4.201','+0.129 (0.064 to 0.195)','<0.001'],['Day orders','3.421','3.454','+0.033 (−0.026 to 0.091)','0.28'],['Night AOV ₹ (per buyer)','474.34','473.89','−0.45 (−6.45 to 5.56)','0.88'],['Margin ₹','326.15','311.96','−14.19 (−20.41 to −7.96)','<0.001']])
s.append(Spacer(1,8)); P('<b>Novelty effect:</b> weekly lift in night orders.')
T([['Week',*range(1,9)],['Lift %',36.6,27.2,12.0,14.4,10.2,12.5,7.5,0.0]])
P('Weeks 7 and 8 have confidence intervals that include zero. Several metrics were tested without a multiple-comparison correction.')
H('M7. AI judgment')
P('An AI assistant (Claude) wrote the cleaning SQL, the analysis code, the dashboard and the first draft of this report. Checks: the pandas and DuckDB pipelines were run separately and returned the same 12 answers.')
P('<b>Where it was wrong:</b> its first experiment cut spread store cost evenly across all night orders, giving −₹8 (control) and −₹33 (free). The dashboard spreads it by city. The report uses the city method, and the experiment margin is also tested without store cost.')
s.append(PageBreak()); H('M3. The 12 questions, with queries')
P('Queries run on the tables built by clean.sql.')
s.append(Preformatted(re.sub(r'```(sql)?\n?','',open('answers.md').read()).replace('# Answer table\n',''),getSampleStyleSheet()['Code'],maxLineLength=85,newLineChars=''))
SimpleDocTemplate('report.pdf',topMargin=40,bottomMargin=40).build(s)
