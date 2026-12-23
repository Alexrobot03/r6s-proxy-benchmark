import subprocess,time,json,sys,threading,os
url=sys.argv[1]; host=sys.argv[2]; ip=sys.argv[3]; n=int(sys.argv[4]); dur=float(sys.argv[5]); pid=int(sys.argv[6]) if len(sys.argv)>6 else 0
clk=os.sysconf('SC_CLK_TCK')
def cpu():
    v=list(map(int,open('/proc/stat').readline().split()[1:]))
    return sum(v), v[3]+v[4]
def pinfo(pid):
    if not pid: return None
    try:
        p=open(f'/proc/{pid}/stat').read().split(); u=int(p[13])+int(p[14])
        rss=int(open(f'/proc/{pid}/status').read().split('VmRSS:')[1].split()[0])
        return u,rss
    except Exception: return None
res=[0]*n; errs=[None]*n
def worker(i):
    cmd=['ip','netns','exec','bench','curl','-sSL','-4','-o','/dev/null','--max-time',f'{dur:.1f}','--resolve',f'{host}:443:{ip}','-w','%{http_code} %{size_download}',url]
    try:
        rr=subprocess.run(cmd,capture_output=True,text=True,timeout=dur+8)
        parts=rr.stdout.split()
        if len(parts)>=2 and parts[0]=='200': res[i]=int(parts[1])
        else: errs[i]=(rr.stderr.strip()[:60] or 'code '+str(parts[:2]))
    except Exception as e: errs[i]=str(e)[:100]
c0=cpu(); p0=pinfo(pid); t0=time.time()
ths=[threading.Thread(target=worker,args=(i,)) for i in range(n)]
for t in ths: t.start()
peak=0; last_cpu=c0; last_p=p0
while any(t.is_alive() for t in ths):
    time.sleep(0.1)
    pi=pinfo(pid)
    if pi: peak=max(peak,pi[1])
    last_cpu=cpu(); last_p=pi or last_p
for t in ths: t.join()
wall=time.time()-t0; c1=cpu(); pi=pinfo(pid) or last_p
dt=c1[0]-c0[0]; di=c1[1]-c0[1]
router_cpu=round((dt-di)/dt*100,1) if dt>0 else 0
proc_cpu=round((pi[0]-p0[0])/clk/wall*100,1) if p0 and pi and wall>0 else 0
tot=sum(res)
print(json.dumps({'host':host,'streams':n,'wall_s':round(wall,2),'bytes':tot,'mbps':round(tot*8/wall/1e6,1),'router_cpu_pct':router_cpu,'proc_cpu_pct':proc_cpu,'peak_rss_mb':round(max(peak,pi[1] if pi else 0)/1024,1),'sizes':res,'errs':[e for e in errs if e]},ensure_ascii=False))
