#!/usr/bin/env python3
"""仅在本机临时提供评分页面，不记录请求内容。"""
import argparse
import json
from html import escape
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from luck import luck_context
from pillar_choices import calendar_choices, picker_data
from score import DISCLAIMER, analyse, highlights, markdown

ROOT = Path(__file__).resolve().parent.parent


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, text, mime="text/plain", code=200):
        data = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/pillars"):
            page = (ROOT / "scripts/score.html").read_text(encoding="utf-8")
            self.send(page.replace("PICKER_DATA", json.dumps(picker_data(), ensure_ascii=False)), "text/html")
        elif self.path == "/rules":
            self.send((ROOT / "scripts/scoring.html").read_text(encoding="utf-8"), "text/html")
        elif self.path in ("/review", "/check","/months","/unmatched"):
            name = {"/review":"review","/check":"source_check","/months":"month_index","/unmatched":"unmatched"}[self.path]
            self.send((ROOT / f"references/{name}.md").read_text(encoding="utf-8"))
        elif self.path.startswith("/book/"):
            books = dict(z="ziping_zhenquan", q="qiongtong_baojian", d="ditiansui_chanwei",
                         y="yuanhai_ziping", s="sanming_tonghui")
            name = books.get(self.path[6:])
            if not name:
                return self.send("",code=404)
            lines = (ROOT / f"references/{name}.md").read_text(encoding="utf8").splitlines()
            body = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
                    '<title>'+escape(lines[0])+'</title><style>body{max-width:48em;margin:auto;padding:1em;color:#132f43;line-height:1.9;overflow-wrap:anywhere}small{color:#546976;margin-right:1em}p:target{background:#fff0bf;scroll-margin-top:25vh}p{margin:.55em 0}a{color:#006f69}</style>']
            for i,line in enumerate(lines,1):
                if not line.strip():
                    continue
                tag = "h3" if line.startswith("#") else "p"
                body.append(f'<{tag} id="L{i}"><small>{i}</small>{escape(line.lstrip("# "))}</{tag}>')
            self.send("".join(body)+"</html>","text/html")
        else:
            self.send("", code=404)

    def do_POST(self):
        host = "127.0.0.1:" + str(self.server.server_port)
        if (self.path not in ("/score", "/choices") or self.headers.get("Host") != host or
                self.headers.get("Origin") != "http://" + host or
                self.headers.get_content_type() != "application/json"):
            return self.send("请从本机评分页提交。", code=403)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 2048:
                raise ValueError("请检查输入长度。")
            args = json.loads(self.rfile.read(length))
            if not isinstance(args, dict) or not all(isinstance(v, str) for v in args.values()):
                raise ValueError("输入格式不正确。")
            if self.path == "/choices":
                options = calendar_choices(int(args.get("year") or 0),args.get("y",""),args.get("m",""))
                return self.send(json.dumps(options, ensure_ascii=False), "application/json")
            if args.get("solarYear"):
                p = args.get("pillars","").split()
                if len(p) != 4:
                    raise ValueError("请依次选完四柱。")
                solar_year = int(args["solarYear"])
                options = calendar_choices(solar_year,p[0],p[1])
                if p[2] not in options or p[3] not in options[p[2]]["hours"]:
                    raise ValueError("该日时不在所选年份的节月内，请核对交节与换日。")
            data = analyse(gender=args.get("gender",""),luck=args.get("luck","").strip(),
                           pillars=args.get("pillars", ""), date_str=args.get("date", ""),
                           time_str=args.get("time", ""), confirmed=args.get("confirmed") == "on",
                           lon=float(args["lon"]) if args.get("lon") else None)
        except ValueError as err:
            return self.send(str(err), code=400)
        if args.get("solarYear"):
            data["notes"][0] = (f"已按 {solar_year} 年立春起的节月核对日柱和时柱。"
                                "交节按北京时间标准时计算，未作经度校正。")
        data["text"] = markdown(data)
        data["disclaimer"] = DISCLAIMER
        for r in data["reports"]:
            if r.get("luck"):
                r["luck_context"] = luck_context(r)
            pros, cons = highlights(r)
            r.update(pros=pros[:2], cons=cons[:2])
        self.send(json.dumps(data, ensure_ascii=False), "application/json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"评分页已在本机启动 {url}   按 Control+C 停止。", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
