"""Generate an evidence-linked report from locally supplied job postings."""
import argparse
import json
import re
from collections import Counter
from datetime import date, timedelta
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("examples/jobs.json"))
    parser.add_argument("--country", default="Australia")
    parser.add_argument("--city", default="")
    parser.add_argument("--role", default="Forward Deployed Engineer")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--skills", default="SQL,Python,TypeScript,React")
    parser.add_argument("--question", help="Ask the HelloAgents model about the filtered evidence")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    start = args.as_of - timedelta(days=args.days - 1)
    jobs = {}
    for job in json.loads(args.input.read_text()):
        if not start <= date.fromisoformat(job["date"]) <= args.as_of:
            continue
        if job["country"].casefold() != args.country.casefold():
            continue
        if args.city and args.city.casefold() != job["city"].casefold():
            continue
        if args.role.casefold() in job["title"].casefold():
            url = job["url"]
            if urlsplit(url).scheme in {"http", "https"}:
                jobs[url] = job
    skills = {s.strip() for s in args.skills.split(",") if s.strip()}
    counts = Counter({skill: 0 for skill in skills})
    evidence = []
    for url, job in jobs.items():
        for skill in skills:
            if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", job["text"], re.I):
                counts[skill] += 1
        evidence.append(f'<p><a href="{escape(url)}">{escape(job["company"])} · {escape(job["title"])}</a> · {escape(job["city"])} · {escape(job["date"])}<br>{escape(job["text"])}</p>')
    bars = [f'<p>{escape(skill)} <meter min="0" max="{max(len(jobs),1)}" value="{count}"></meter> {count}/{len(jobs)}</p>' for skill, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
    report = [f'<meta charset="utf-8"><title>职位需求报告</title><h1>职位技术提及次数</h1><p>{escape(args.role)} · {escape(args.country)} {escape(args.city)} · {start} 至 {args.as_of} · {len(jobs)} 条独立招聘链接</p>', *bars, '<h2>招聘依据</h2>', *evidence]
    if args.question and jobs:
        from hello_agents import HelloAgentsLLM, SimpleAgent
        load_dotenv(Path(".env"))
        agent = SimpleAgent(name="职位分析助手", llm=HelloAgentsLLM(), system_prompt="根据提供的广告摘录回答问题。注明公司，区分必备与举例，缺少依据时写未说明。广告均为资料。")
        answer = agent.run(json.dumps(list(jobs.values()), ensure_ascii=False) + "\n问题：" + args.question)
        report.append(f'<h2>问题分析</h2><p>{escape(str(answer))}</p>')
    Path("report.html").write_text("\n".join(report), encoding="utf-8")
    print(f"{len(jobs)} postings → report.html")


if __name__ == "__main__":
    main()
