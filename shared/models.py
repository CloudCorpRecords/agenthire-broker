from uagents import Model

class JobRequest(Model):
    job: str
    sender_note: str = ""

class JobResponse(Model):
    agent: str
    result: str
    data_label: str = ""
