# Resume uma amostra do comando sample: só os quadros que mais aparecem, com a hierarquia.
import re, sys
for arq in sys.argv[1:]:
    try: linhas = open(arq, errors="replace").read().split("\n")
    except OSError: continue
    print("=====", arq); saiu = 0
    for l in linhas:
        m = re.match(r"^([ +!:|]*)(\d+) (.*?)  \(in ([^)]*)\)", l)
        if m and int(m[2]) >= 250 and not re.search(r"mach_msg|__psynch|kevent|workq|semaphore|start_wqthread|_dispatch_|thread_start", m[3]):
            print("%3d %5s %s [%s]" % (len(m[1]), m[2], m[3][:150], m[4])); saiu += 1
            if saiu > 150: break
