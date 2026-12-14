"""Check the installed .deb in a fresh Ubuntu 22.04 runtime container."""
import pathlib,subprocess,os,tempfile,socket,time
root=pathlib.Path('/opt/appeal');exe=root/'Appeal'
env=dict(os.environ,SDL_AUDIODRIVER='dummy',LIBGL_ALWAYS_SOFTWARE='1')
for binary in [exe,*root.glob('Modules/*/*.so'),*root.glob('Plugins/*/*/*.so')]:
 result=subprocess.run(['ldd',str(binary)],text=True,capture_output=True,check=True)
 assert 'not found' not in result.stdout,(binary,result.stdout)
with tempfile.TemporaryDirectory(prefix='appeal-deb-') as temporary:
 temp=pathlib.Path(temporary)
 for manifest in sorted(root.glob('Plugins/*/*/Package.json')):
  import json
  data=json.loads(manifest.read_text());script=temp/'Probe.Appeal'
  script.write_text(f'Add_Dynamic_Module {data["module"]} {data["id"]}\nPrint LOADED\nDone\n')
  result=subprocess.run([str(exe),str(script)],env=env,cwd=temp,text=True,capture_output=True,timeout=15)
  assert result.returncode==0 and not result.stderr and 'LOADED' in result.stdout,(data['id'],result.stdout,result.stderr)
  print('INSTALLED '+data['id'],flush=True)
 server_script=temp/'Server.Appeal';kit=pathlib.Path('/source/Packaging/Network_Test_Kit')
 server_script.write_text((kit/'Server.Appeal').read_text().replace('0.0.0.0','127.0.0.1'))
 server=subprocess.Popen([str(exe),str(server_script)],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  for _ in range(100):
   try:
    with socket.create_connection(('127.0.0.1',34567),timeout=.2):break
   except OSError:time.sleep(.05)
  else:raise RuntimeError('Installed Network server did not listen')
  result=subprocess.run([str(exe),str(kit/'Client.Appeal')],env=env,input='127.0.0.1\n',text=True,capture_output=True,timeout=12)
  assert result.returncode==0 and not result.stderr and 'APPEAL_LAN_TEST' in result.stdout.splitlines(),(result.stdout,result.stderr)
 finally:
  out,err=server.communicate('\n',timeout=10)
  assert server.returncode==0 and not err,(out,err)
 # The actual GTK app must stay open without a startup failure.
 app=subprocess.Popen([str(exe),str(root/'Apps/Utility/App_Browser')],env=env,cwd=temp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  app.communicate(timeout=4)
  raise AssertionError('App Browser exited during startup')
 except subprocess.TimeoutExpired:
  # SDL installs a SIGTERM handler; end this startup-only probe explicitly.
  app.kill();out,err=app.communicate(timeout=10)
  assert 'Error:' not in err and 'Error:' not in out,(out,err)
print('CLEAN_DEB_INSTALL_PASSED: all plugin loads, TCP echo roundtrip, GTK App Browser startup',flush=True)

