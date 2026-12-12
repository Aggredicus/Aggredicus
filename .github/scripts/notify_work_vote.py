"""One public mention notification for newly created owner ballots."""
import json,os,re,urllib.request,pathlib
def request(query,variables):
    req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":query,"variables":variables}).encode(),headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"Development-Hub-Work-Vote"})
    with urllib.request.urlopen(req,timeout=30) as res: result=json.load(res)
    if result.get("errors"): raise RuntimeError("GitHub discussion notification API error")
    return result["data"]
def get_fields(body):
    fields={}; current=None
    for line in body.splitlines():
        if line.startswith("### "):
            current=line[4:].strip();fields[current]=""
        elif current and line.strip():
            fields[current]+=" "+line.strip()
    return {k:v.strip() for k,v in fields.items()}
def main():
    ev=json.loads(pathlib.Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    d=ev.get("discussion",{})
    if ev.get("action")!="created" or (d.get("user") or {}).get("login","").lower()!="aggredicus": return
    f=get_fields(d.get("body",""))
    if f.get("What would you like to see?")!="Work Approval Vote" and d.get("category",{}).get("slug")!="work-approval-votes": return
    raw=f.get("Voting contributors (@GitHub usernames)","").replace(","," ").split()
    if not 1<=len(raw)<=20 or any(not re.fullmatch(r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?",x) for x in raw) or len(set(x.lower() for x in raw))!=len(raw): return
    try:
        q=int(f.get("Minimum votes for quorum",""));h=int(f.get("Voting period in hours",""));t=f.get("Minimum approvals (optional)",""); threshold=len(raw)//2+1 if t in ("","_No response_","No response") else int(t)
        if not 1<=q<=len(raw) or not 1<=h<=720 or not len(raw)//2+1<=threshold<=len(raw): return
    except ValueError: return
    target=f.get("Target repository URL (optional)","")
    if not re.fullmatch(r"https://github\.com/Aggredicus/[A-Za-z0-9_.-]+/?",target) or target.rstrip("/").lower().split("/")[-1] in (".github","aggredicus","aggredicus.github.io","conscios"): return
    if not f.get("Approved work scope") or not f.get("Acceptance criteria"): return
    marker="<!-- development-hub-work-vote-notice-v1 -->"
    cursor=None
    while True:
        page=request("""query($number:Int!,$cursor:String){repository(owner:"Aggredicus",name:"Aggredicus"){discussion(number:$number){id comments(first:100,after:$cursor){nodes{body author{login}} pageInfo{hasNextPage endCursor}}}}}""",{"number":d["number"],"cursor":cursor})["repository"]["discussion"]
        if any(marker in c["body"] and (c.get("author") or {}).get("login") in ("github-actions[bot]","github-actions") for c in page["comments"]["nodes"]): return
        if not page["comments"]["pageInfo"]["hasNextPage"]: break
        cursor=page["comments"]["pageInfo"]["endCursor"]
    body=marker+"\n**Work Approval Vote — requested contributors**\n\n"+" ".join(raw)+"\n\nPlease read the exact scope above. Cast one unedited top-level comment: `VOTE APPROVE`, `VOTE REJECT`, or `VOTE ABSTAIN`. Voting closes after "+str(h)+" hours or when all named voters respond. Quorum: "+str(q)+"; approvals required: "+str(threshold)+". No response is not approval.\n\n[Current ballot status](https://aggredicus.github.io/opportunities.html#work-votes)"
    request("""mutation($id:ID!,$body:String!){addDiscussionComment(input:{discussionId:$id,body:$body}){comment{id}}}""",{"id":page["id"],"body":body})
    print("Vote notification comment created; delivery depends on recipients' GitHub settings.")
if __name__=="__main__":main()
