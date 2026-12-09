"""快捷筛选与显式表达式组合，原始筛选交给 SigNoz 解释。"""

def literal(value):
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


def like_literal(value):
    return str(value).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def expression(signal, args):
    parts = []
    if args.get("filter"):
        parts.append("(" + args["filter"] + ")")
    if args.get("service"):
        parts.append("resource.service.name = " + literal(args["service"]))
    if signal == "logs":
        if args.get("severity"):
            parts.append("severity_text ILIKE " + literal(like_literal(args["severity"]) + "%"))
        if args.get("searchText"):
            scope = args.get("searchScope", "body")
            text = args["searchText"]
            if scope == "body":
                parts.append("body CONTAINS " + literal(like_literal(text)))
            elif scope == "all":
                parts.append("search(" + literal(text) + ")")
            else:
                parts.append("search(" + literal(text) + ", " + scope + ")")
    else:
        if args.get("operation"):
            parts.append("name = " + literal(args["operation"]))
        if "error" in args:
            parts.append("has_error = " + str(args["error"]).lower())
        for parameter, op in (("minDuration", ">="), ("maxDuration", "<=")):
            if parameter in args:
                parts.append("duration_nano " + op + " " + literal(args[parameter]))
    return " AND ".join(parts)


def field(name, signal):
    for context in ("resource", "attribute", "scope", "log", "body", "span", "trace"):
        if name.startswith(context + "."):
            return {"name": name[len(context) + 1:], "signal": signal, "fieldContext": context}
    # tag 是历史 Trace 参数别名，实际协议使用 attribute。
    if name.startswith("tag."):
        return {"name": name[4:], "signal": signal, "fieldContext": "attribute"}
    return {"name": name, "signal": signal}


def order(raw):
    pieces = raw.rsplit(" ", 1)
    if len(pieces) == 2 and pieces[1].lower() in ("asc", "desc"):
        name, direction = pieces[0], pieces[1].lower()
    else:
        name, direction = raw, "desc"
    return {"key": {"name": name}, "direction": direction}
