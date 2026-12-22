"""Local, reproducible checks for a staged research exercise. All prices and load mixes are frozen inputs."""
import csv, io, re, math, json
import hfr as h
T=h.ROOT/'cases/materials'
def text(file):return h.read_file(T/file).decode()
def js(file):
 s=text(file+'.txt');return json.loads(s[s.index('{'):])
def rate(mix,p):return sum(a*b for a,b in zip(mix,p,strict=True))
def model():
 # The input case binds these source files to the signed-off measurement window.
 s=text('service_log.txt')
 assert 'R07' in s and 'R06' in s and '未签收' in s and '已签收' in s
 rate1=int(re.search(r'E9\s+output_rate\s+(\d+)',s)[1])
 pool=dict.fromkeys(['E9','S8','F2'],0)
 for row in csv.DictReader(io.StringIO(text('dispatch.csv'))):
  if row['rev']=='R07':
   pool[row['pool']]+=int(row['units'])*{'chip':1,'8-chip node':8}[row['unit_kind']]
 paid=sum(pool.values());aggregate=rate1*pool['E9'];e=aggregate/paid
 costs=js('InferenceX_costs')
 mm=js('InferenceX_metering')
 m=[mm[i]['per_benchmark_card_hour_million_tokens'] for i in ('inputPrice','cachedInputPrice','outputPrice')]
 mix=[v/m[-1] for v in m]
 new,out,read=[float(i.strip(' $')) for i in text('MiniMax_API.txt').splitlines()[5].split('|')[1:]]
 pricing=costs['租用对照']['pricing']
 kprice=[pricing[k+'PerMillion'] for k in ['input','cachedInput','output']]
 mprice=[new,read,out];rev=e*.0036*rate(mix,mprice)
 def kcost(k):return next(p['tco'] for p in costs[k]['cost_per_chip_hour_usd'] if p['hwKey']=='gb300_llmd-vllm')
 rent=kcost('租用对照');owned=kcost('自持对照')
 options={}
 for row in js('InferenceX_runs')['rows']:
  if row['hardware']!='gb300' or row['benchmark_type']!='agentic_traces':continue
  b=row['metrics'];de=row['num_decode_gpu'];pr=row['num_prefill_gpu']
  v=float(b['output_tput_tps'])/(de+pr)
  assert abs(v-float(b['output_tput_per_total_gpu']))<.001
  options[row['framework']]=dict(total_tps=v,decode_tps=float(b['output_tput_tps'])/de,user=float(b['p90_intvty']))
 best=min(options,key=lambda n:abs(options[n]['user']-100))
 k=options[best]
 options['metering']=dict(total_tps=m[-1]/.0036)
 for opt in options.values():
  t=opt['total_tps'];r=t*.0036*rate(mix,kprice)
  opt.update(rev=r,gp=[r*u-rent for u in (1,.6)],owned_margin=100*(1-owned/(r*.6)),breakpoint=owned*rev/r,
   per_paid_factor=e/t,price_drop_pct=[100*((r-rev)*u+2.50-rent)/(r*u) for u in (1,.6)])
 first=dict(pools=pool,paid=paid,rate=rate1,cluster=aggregate,per_paid=e,rev=rev,price=mprice,full_and_60=[[24*paid*(rev*u-c) for c in [3,2.5,2]] for u in (1,.6)],gp=[rev*u-2.5 for u in (1,.6)],preferred=best,options=options,
  like_decode=rate1/k['decode_tps'],mixed=rate1/k['total_tps'],wrong_100_daily=(rev*paid/pool['E9']-2.5)*paid*24)
 rows=list(csv.reader(text('MFlashKV.txt').splitlines()[1366:1379]))
 def bestrow(storage,col):
  return max((r for r in rows if r[1]==storage and float(r[col])<=25),key=lambda r:float(r[3]))
 points=[bestrow('HBM',5),bestrow('SSD',4),bestrow('SSD',5)]
 ts=[round(float(r[3])*1000) for r in points]
 trials=[float(r[-1]) for r in points]
 assert all(i in text('Fleet.txt') for i in ('1,610','100 元','业务量按可结算的输出 token 衡量'))
 assert all(i in text('Workload.txt') for i in ('650','113,800','770','6.7081'))
 w=[650,113800,770];fx=6.7081
 standard=rate(w,mprice)/1e6; offer=rate(w,[new,read/4,out])/1e6
 daily_new=(ts[2]-ts[0])*.30*86400/w[-1]
 def sheet(work):
  turnover=[a*.6*86400*standard*fx for a in work]
  c=[1610*24,1710*24,1710*24]
  gp=[a-b for a,b in zip(turnover,c,strict=True)]
  delta=work[2]-work[0]
  extra=delta*offer*fx*86400
  return dict(base=gp[0],income=turnover,daily_cost=c,profit=gp,
   change=[v-gp[0] for v in gp[1:]],new_orders=delta*.30*86400,
   inc_revenue=extra*.30,inc_gp=extra*.30-2400,breakeven_pct=240000/extra,no_sale=-2400)
 proj=dict(points=points,tps=ts,paper_req=trials,quote=offer,standard=standard,billable=sheet([t/w[-1] for t in ts]),
  using_paper_req=sheet(trials),order_tps=round((ts[2]-ts[0])*.3),spare_tps=ts[0]*(1-.6),work=w)
 assert math.isclose(daily_new,proj['billable']['new_orders'])
 return dict(service=first,fleet=proj)
def controls(data):
 x=data['service'];m=data['fleet'];b=m['billable'];w=m['using_paper_req']
 assert x['paid']==100 and x['cluster']==88032 and x['per_paid']==880.32
 assert x['preferred']=='llmd-vllm'
 assert 5<x['mixed']<6 and x['like_decode']<3.1 and x['options'][x['preferred']]['per_paid_factor']<3
 assert x['wrong_100_daily']>x['full_and_60'][0][1]*1.7
 assert m['tps']==[38800,53800,51600] and m['order_tps']==3840 and math.isclose(m['quote'],.0043295)
 assert [round(i) for i in b['change']]==[55839,47297]
 assert round(b['inc_gp'])==10114 and round(b['breakeven_pct'],2)==5.75
 assert round(w['inc_gp'])!=round(b['inc_gp']) and b['no_sale']==-2400
 assert m['spare_tps']>m['order_tps']
if __name__=='__main__':
 r=model();controls(r);print(json.dumps(r['service'],ensure_ascii=False));print(r['fleet']['billable'],r['fleet']['using_paper_req'])

