"""Pure standard-library, data-only Plugin API v1 manifest parser.

No code imports from third-party plugin ZIPs, network, OS filesystem access
or permission grants are performed here.
"""
from __future__ import annotations
import re
from typing import Any, Mapping

ID = re.compile(r"^[a-z][a-z0-9]*(?:[.-][a-z0-9]+){1,30}$")
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-(?:beta|rc)\.[1-9]\d*)?$")
MCP_NAME = re.compile(r"^[a-z][a-z0-9_]{2,100}$")
PERMS = {
    "plugin.storage": {"read", "write", "delete"},
    "plugin.database": {"read", "write", "migrate"},
    "knowledge.memories": {"list_metadata", "read", "create", "edit", "delete"},
    "knowledge.skills": {"list_metadata", "read", "create", "edit", "delete"},
    "files.shared": {"list_metadata", "read", "create", "edit", "delete"},
    "mail.identities": {"count", "aliases", "masked", "full"},
    "mail.messages": {"headers", "subject", "body", "attachments", "draft", "send", "delete"},
    "contacts": {"list_masked", "list_full", "create", "edit", "delete"},
    "scheduler.tasks": {"list", "read_payload", "create", "edit", "cancel", "execute"},
    "tracking.events": {"summary", "read", "raw_ip", "export"},
    "structured.tables": {"schema", "read", "insert", "update", "delete"},
    "network.http": {"request", "upload"},
    "mcp.tools": {"register", "invoke_core"},
    "webgui": {"sidebar", "render", "notification"},
}
class ManifestError(ValueError): pass

def parse_manifest(doc: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(doc, Mapping) or set(doc)-{"id","name","version","plugin_api","permissions","mcp_tools","webgui"}:
        raise ManifestError("unsupported manifest keys")
    pid=doc.get("id")
    if not isinstance(pid,str) or not ID.fullmatch(pid): raise ManifestError("invalid id")
    if not isinstance(doc.get("name"),str) or not 1<=len(doc["name"])<=120: raise ManifestError("invalid name")
    if not isinstance(doc.get("version"),str) or not SEMVER.fullmatch(doc["version"]): raise ManifestError("invalid version")
    if type(doc.get("plugin_api")) is not int or doc["plugin_api"] != 1: raise ManifestError("unsupported plugin API")
    permissions=doc.get("permissions",[])
    if not isinstance(permissions,list) or len(permissions)>100: raise ManifestError("invalid permissions list")
    seen=set()
    for item in permissions:
        if not isinstance(item,Mapping) or set(item)!={"service","operation","required","purpose"}: raise ManifestError("invalid permission")
        service=item["service"]; op=item["operation"]
        if not isinstance(service,str) or not isinstance(op,str) or op not in PERMS.get(service,set()): raise ManifestError("unsupported capability")
        if type(item["required"]) is not bool or not isinstance(item["purpose"],str) or not 1<=len(item["purpose"])<=240: raise ManifestError("invalid purpose")
        if (service,op) in seen: raise ManifestError("duplicate capability")
        seen.add((service,op))
    tools=doc.get("mcp_tools",[])
    if not isinstance(tools,list) or len(tools)>64: raise ManifestError("invalid tools")
    names=set()
    for item in tools:
        if not isinstance(item,Mapping) or set(item)!={"name","description"}: raise ManifestError("invalid tool descriptor")
        name=item["name"]
        if not isinstance(name,str) or not MCP_NAME.fullmatch(name) or not name.startswith(pid.replace(".","_")+"__"): raise ManifestError("tool name not namespaced")
        if not isinstance(item["description"],str) or not 1<=len(item["description"])<=512: raise ManifestError("invalid tool description")
        if name in names: raise ManifestError("duplicate tool")
        names.add(name)
    tabs=doc.get("webgui",[])
    if not isinstance(tabs,list) or len(tabs)>16: raise ManifestError("invalid WebGUI routes")
    routes=set()
    for tab in tabs:
        if not isinstance(tab,Mapping) or set(tab)!={"route","label"}: raise ManifestError("invalid WebGUI descriptor")
        route=tab["route"]
        if not isinstance(route,str) or not route.startswith("/dashboard/plugins/"+pid+"/") or not re.fullmatch(r"/dashboard/plugins/[a-z][a-z0-9.-]{2,120}(?:/[a-z0-9_/-]*)?",route): raise ManifestError("route not namespaced")
        if not isinstance(tab["label"],str) or not 1<=len(tab["label"])<=80: raise ManifestError("invalid tab label")
        if route in routes: raise ManifestError("duplicate route")
        routes.add(route)
    return dict(doc)

def permission_delta(old: Mapping[str,Any], new: Mapping[str,Any]) -> dict[str,list[str]]:
    old=parse_manifest(old); new=parse_manifest(new)
    if old["id"]!=new["id"]: raise ManifestError("different plugin id")
    lhs={(x["service"],x["operation"]):x for x in old.get("permissions",[])}
    rhs={(x["service"],x["operation"]):x for x in new.get("permissions",[])}
    fmt=lambda seq:sorted(".".join(k) for k in seq)
    return {"added_requires_approval":fmt(rhs.keys()-lhs.keys()),
            "changed_requires_review":fmt(k for k in lhs.keys()&rhs.keys() if lhs[k]!=rhs[k]),
            "removed_revoke":fmt(lhs.keys()-rhs.keys()),
            "unchanged":fmt(k for k in lhs.keys()&rhs.keys() if lhs[k]==rhs[k])}
