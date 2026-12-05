import unittest
from postmaster_plugin_sdk import parse_manifest, permission_delta, ManifestError

def demo():
    return {"id":"com.postmaster.demo","name":"Demo","version":"0.1.0",
            "plugin_api":1,"permissions":[{"service":"knowledge.memories","operation":"read",
            "required":False,"purpose":"Read selected memories"}],
            "mcp_tools":[{"name":"com_postmaster_demo__preview","description":"Preview"}],
            "webgui":[{"route":"/dashboard/plugins/com.postmaster.demo/home","label":"Demo"}]}

class ManifestTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_manifest(demo())["id"],"com.postmaster.demo")
    def test_invalid_privilege(self):
        data=demo(); data["permissions"][0]["service"]="core.sqlite"
        with self.assertRaises(ManifestError):parse_manifest(data)
    def test_tool_namespace(self):
        data=demo(); data["mcp_tools"][0]["name"]="mail_send"
        with self.assertRaises(ManifestError):parse_manifest(data)
    def test_delta(self):
        old=demo(); new=demo(); new["permissions"].append({"service":"files.shared","operation":"read","required":False,"purpose":"Read selected files"})
        self.assertIn("files.shared.read",permission_delta(old,new)["added_requires_approval"])
if __name__=="__main__":unittest.main()
