"""Run a Python file inside the open Unreal Editor via Python remote execution."""
import sys, time
sys.path.append(r"C:/Program Files/Epic Games/UE_5.8/Engine/Plugins/Experimental/PythonScriptPlugin/Content/Python")
import remote_execution as re

script = sys.argv[1].replace("\\", "/")
rex = re.RemoteExecution()
rex.start()
for _ in range(60):
    if rex.remote_nodes:
        break
    time.sleep(1)
if not rex.remote_nodes:
    sys.exit("no editor found")
rex.open_command_connection(rex.remote_nodes[0]["node_id"])
res = rex.run_command(f"exec(open(r'{script}').read())", exec_mode=re.MODE_EXEC_STATEMENT, unattended=False)
print(res.get("success"), res.get("result"))
for o in res.get("output", []):
    print(o.get("type"), o.get("output"))
rex.stop()
