# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json

class DeadlineCheck(gl.Contract):
    total_checks: u256
    last_topic: str
    last_source_url: str
    last_deadline: str
    last_status: str
    last_evidence: str
    last_checker: str
    def __init__(self):
        self.total_checks = u256(0)
        self.last_topic = ""
        self.last_source_url = ""
        self.last_deadline = ""
        self.last_status = "none"
        self.last_evidence = ""
        self.last_checker = ""
    @gl.public.write
    def check_deadline(self, topic: str, source_url: str, today: str) -> str:
        topic = topic.strip(); source_url = source_url.strip(); today = today.strip()
        if not topic or len(topic) > 200: raise gl.vm.UserError("topic must be 1-200 characters")
        if not source_url.startswith(("https://", "http://")): raise gl.vm.UserError("bad url")
        if len(today) != 10: raise gl.vm.UserError("today must be YYYY-MM-DD")
        def leader_fn():
            page = gl.nondet.web.render(source_url, mode="text")
            prompt = "Find the deadline for this topic on one web page. Topic: " + topic + " Today is " + today + " Source: " + source_url + " Page text: " + page[:6000] + " Extract the deadline date in YYYY-MM-DD if the page states one for this topic, else empty. Status: open if deadline is today or later, closed if deadline is before today, not_found if no deadline for this topic is stated. Copy one short evidence quote max 200 chars or empty. Reply ONLY JSON with keys deadline, status, evidence."
            raw = gl.nondet.exec_prompt(prompt)
            data = json.loads(raw[raw.find('{'):raw.rfind('}')+1])
            status = str(data.get("status","not_found")).lower()
            if status not in ("open","closed","not_found"): status = "not_found"
            return json.dumps({"deadline": str(data.get("deadline",""))[:10], "status": status, "evidence": str(data.get("evidence",""))[:200]}, sort_keys=True)
        result = gl.eq_principle.strict_eq(leader_fn)
        data = json.loads(result)
        self.total_checks = u256(int(self.total_checks)+1)
        self.last_topic = topic; self.last_source_url = source_url
        self.last_deadline = data["deadline"]; self.last_status = data["status"]
        self.last_evidence = data["evidence"]
        self.last_checker = str(gl.message.sender_address)
        return result
    @gl.public.view
    def get_state(self) -> str:
        return json.dumps({"total_checks": int(self.total_checks), "last_topic": self.last_topic, "last_source_url": self.last_source_url, "last_deadline": self.last_deadline, "last_status": self.last_status, "last_evidence": self.last_evidence, "last_checker": self.last_checker}, sort_keys=True)
