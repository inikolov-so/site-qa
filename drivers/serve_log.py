# Сървър за пробата с истински пръст: вкарва дневник на всеки кадър в страницата и записва какво казва тя.
#   python3 serve_log.py <папка> <порт> <изход.jsonl>
import sys, functools, json, time, os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
PROBE = r"""<script>(function(){
window.__filmTrace=window.__filmTrace||[];var L=[],lost=0,q=function(s){return document.querySelector(s)};
function f(t){var st=q('.film__stage'),m=q('.film__media'),c=q('.film__canvas.is-on'),x=q('.film__fx'),e=q('.film'),v=window.visualViewport;
 if(st){var r=st.getBoundingClientRect(),mr=m.getBoundingClientRect();
 L.push([Math.round(t*10)/10,Math.round(scrollY*100)/100,+r.top.toFixed(2),+r.height.toFixed(2),+mr.top.toFixed(2),+mr.height.toFixed(2),innerHeight,v?+v.height.toFixed(2):0,v?+v.offsetTop.toFixed(2):0,+(e.dataset.s||-1),c?c.width:0,c?c.height:0,x?x.width:0,x?x.height:0,x?+(x.style.opacity||0):0,document.documentElement.scrollHeight,m.style.transform||'',(function(){var z=__filmTrace,k=z.length?z[z.length-1]:null;if(z.length>400)z.splice(0,300);return k?k[0]*60+k[1]+(k[2]?0:.5):-1})(),x?+getComputedStyle(x).opacity:-1])}
 requestAnimationFrame(f)}
requestAnimationFrame(f);
setInterval(function(){if(!L.length)return;var b=L;L=[];fetch('/__log',{method:'POST',body:JSON.stringify(b)}).catch(function(){})},1000);
document.addEventListener('webglcontextlost',function(){fetch('/__mark?webglcontextlost',{method:'POST'})},true);addEventListener('error',function(e){fetch('/__mark?js-'+encodeURIComponent(e.message),{method:'POST'})});
addEventListener('load',function(){setTimeout(function(){var st=q('.film__stage');if(!st)return;
 // белези: квадрат в лепкавата сцена, квадрат в кадъра и квадрат с fixed → къде са наистина на екрана се вижда във видеото
 [['#f0f',st,0],['#0f0',q('.film__media'),16],['#ff0',document.body,32]].forEach(function(a){var d=document.createElement('i');d.style.cssText='position:'+(a[1]===document.body?'fixed':'absolute')+';left:'+a[2]+'px;top:300px;width:14px;height:14px;z-index:99;pointer-events:none;background:'+a[0];a[1].appendChild(d)});
 var p=document.createElement('div');p.style.cssText='position:absolute;visibility:hidden;width:1px;height:100svh';document.body.appendChild(p);var s=p.offsetHeight;p.style.height='100lvh';var l=p.offsetHeight;p.style.height='100dvh';var d2=p.offsetHeight;p.remove();
 fetch('/__mark?units-svh'+s+'-lvh'+l+'-dvh'+d2+'-screen'+screen.height+'-inner'+innerHeight+'-ua'+encodeURIComponent(navigator.userAgent),{method:'POST'})},3000)});
})()</script>"""
out = open(sys.argv[3], "a", buffering=1)
class S(ThreadingHTTPServer):
    request_queue_size = 512; daemon_threads = True
class H(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8", "ignore")
        out.write(json.dumps({"at": time.time(), "path": self.path, "rows": json.loads(raw) if self.path == "/__log" else None}) + "\n")
        self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
    def do_GET(self):
        p = self.path.split("?")[0]; p = p + "index.html" if p.endswith("/") else p
        f = os.path.join(sys.argv[1], p.lstrip("/"))
        if p.endswith(".html") and os.path.isfile(f):
            b = open(f, encoding="utf-8").read().replace("</body>", PROBE + "</body>").encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        super().do_GET()
S(("0.0.0.0", int(sys.argv[2])), functools.partial(H, directory=sys.argv[1])).serve_forever()
