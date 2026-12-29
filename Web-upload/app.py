from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from agent import investigate, report, Path, json
from urllib.parse import urlsplit,parse_qs
import base64
def render(data):
    page=Path('page.html').read_text(encoding='utf8')
    obj=dict(data=data,run=json.loads(Path('evidence/run.json').read_text()),md=report(data))
    return page.replace('DATA_HERE',json.dumps(obj).replace('<',r'\u003c')).replace('MASK_HERE',base64.b64encode(Path('evidence/masks.png').read_bytes()).decode())
def cached():
    return json.loads(Path('evidence/search.json').read_text())
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path)
        if path.path!='/':
            return self.send_error(404)
        try:
            q=parse_qs(path.query).get('q',[''])[0]
            html=render(investigate(q) if q else cached())
        except Exception:
            return self.send_error(502,'Use English terms or check Europe PMC connection')
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode())
if __name__=='__main__':
    Path('offline.html').write_text(render(cached()),encoding='utf8')
    print('http://127.0.0.1:8501',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8501),Handler).serve_forever()
