"""A toy queue: a received job is hidden, not deleted. It returns after the hide time unless the worker says done."""


class Queue:
    def __init__(self, hide):
        self.hide = hide
        self.jobs = {}                      # id -> time it becomes visible again (0 = visible now)

    def put(self, job):
        self.jobs[job] = 0

    def take(self, now):
        for job, at in self.jobs.items():
            if at <= now:
                self.jobs[job] = now + self.hide
                return job
        return None

    def keep_hidden(self, job, now):        # the heartbeat
        self.jobs[job] = now + self.hide

    def done(self, job):
        self.jobs.pop(job, None)
