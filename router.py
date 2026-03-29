#!/usr/bin/env python3
"""router - HTTP path router with parameters, wildcards, and middleware."""
import sys, re

class Router:
    def __init__(self):
        self.routes = []
        self.middleware = []
    def use(self, mw):
        self.middleware.append(mw)
    def add(self, method, pattern, handler):
        regex = re.sub(r":(\w+)", r"(?P<\1>[^/]+)", pattern)
        regex = regex.replace("*", ".*")
        self.routes.append((method.upper(), re.compile(f"^{regex}$"), handler))
    def get(self, pattern, handler): self.add("GET", pattern, handler)
    def post(self, pattern, handler): self.add("POST", pattern, handler)
    def match(self, method, path):
        for m, regex, handler in self.routes:
            if m == method.upper() or m == "*":
                match = regex.match(path)
                if match:
                    return handler, match.groupdict()
        return None, {}
    def dispatch(self, method, path, ctx=None):
        ctx = ctx or {}
        for mw in self.middleware:
            ctx = mw(method, path, ctx)
            if ctx is None: return None
        handler, params = self.match(method, path)
        if handler:
            return handler(params, ctx)
        return None

def test():
    r = Router()
    r.get("/users/:id", lambda p, c: f"user-{p['id']}")
    r.post("/users", lambda p, c: "created")
    r.get("/files/*", lambda p, c: "file")
    assert r.dispatch("GET", "/users/42") == "user-42"
    assert r.dispatch("POST", "/users") == "created"
    assert r.dispatch("GET", "/files/a/b/c") == "file"
    assert r.dispatch("DELETE", "/users/1") is None
    log = []
    r.use(lambda m, p, c: {**c, "logged": True} if log.append(m) or True else c)
    r.dispatch("GET", "/users/1")
    assert log == ["GET"]
    print("router: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: router.py --test")
