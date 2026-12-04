#!/usr/bin/env python3
"""Exercise wrapper arguments with a Docker stub; never contact a daemon."""
import json,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
IMAGE_ID='sha256:'+'a'*64
PLATFORM_ID='sha256:'+'b'*64
class Wrappers(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.log=self.root/'calls.jsonl'
  self.repo=self.root/'checkout'
  for directory, names in [('soso/build', ('installation.py','cache.py','ownership.py')), ('scripts', ('build.sh','project-lock.sh','monitor_build.py')), ('build-container', ('build-image.sh','run.sh','image-identity.sh'))]:
   (self.repo/directory).mkdir(parents=True)
   for name in names: shutil.copy2(HERE.parent/directory/name, self.repo/directory/name)
  shutil.copytree(HERE.parent/'soso',self.repo/'soso',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
  (self.repo/'soso/assets/library_site.py').write_text('import sys\nassert "--stage" in sys.argv\n')
  stub=self.root/'docker'
  stub.write_text('#!'+shutil.which('python3')+'\n'+"""
import os,sys,json
from pathlib import Path
args=sys.argv[1:]
with open(os.environ["DOCKER_TEST_LOG"],"a") as f:
 f.write(json.dumps({"args":args,"platform":os.environ.get("DOCKER_DEFAULT_PLATFORM")})+"\\n")
if args[:2] == ['image', 'inspect']:
 if '--platform' in args:
  marker=Path(os.environ['DOCKER_TEST_LOG']).with_suffix('.platform-failure')
  if os.environ.get('DOCKER_FAIL_PLATFORM_ONCE') and not marker.exists():
   marker.touch()
   sys.exit(1)
  is_index_id = args[-1] == 'sha256:'+'a'*64
  print('sha256:'+'a'*64 if is_index_id and os.environ.get('DOCKER_ID_INSPECT_RETURNS_INDEX') else 'sha256:'+'b'*64)
 elif '{{.Id}} {{.Os}}/{{.Architecture}}' in args:
  print('sha256:'+'a'*64+' linux/arm64')
 else:
  print('sha256:' + ('c' if os.environ.get('DOCKER_TAG_MOVED') else 'a')*64)
if args[0] == 'run':
 mounts=[x for x in args if x.startswith('type=bind,') and 'dst=/output' in x]
 output=Path(mounts[0].split('src=',1)[1].split(',dst=',1)[0])
 if 'verify' in args:
  sys.exit(7 if os.environ.get('DOCKER_FAIL') == 'verify' else 0)
 export='/scripts/export_site.py' in args
 if not export:
  (output/'build-logs').mkdir()
  (output/'build-logs'/'compile.log').write_text('test compile log')
 if os.environ.get('DOCKER_FAIL') == ('export' if export else 'compile'):
  sys.exit(7)
 if export:
  (output/'site').mkdir()
  (output/'site'/'index.html').write_text(os.environ.get('BUILD_TEXT','built'))
  (output/'site-export.json').write_text(json.dumps({'files': ['index.html'], 'build': os.environ.get('BUILD_TEXT','built')}))
""")
  stub.chmod(0o755);self.env=dict(os.environ,PATH=str(self.root)+os.pathsep+os.environ['PATH'],DOCKER_TEST_LOG=str(self.log));self.env.pop('IMAGE_TAG',None);self.env.pop('DOCKER_DEFAULT_PLATFORM',None)
 def tearDown(self):self.tmp.cleanup()
 def calls(self):return [json.loads(x) for x in self.log.read_text().splitlines()]
 def run_script(self,name,*args):
  if name=='project-build':
   env=dict(self.env,BUILD_DIR=str(args[0]))
   command=[self.repo/'scripts/build.sh']
  else:
   env=self.env
   command=[HERE/name,*map(str,args)]
  return subprocess.run(command,env=env,capture_output=True,text=True)
 def test_build_native_and_matching_tag(self):
  self.env['PLATFORM']='invalid-ignored';self.assertEqual(self.run_script('build-image.sh').returncode,0);c=self.calls()[0];self.assertNotIn('--platform',c['args']);self.assertIn('soso-builder:development',c['args']);self.assertIsNone(c['platform'])
 def test_run_native_and_matching_tag(self):
  self.assertEqual(self.run_script('run.sh',HERE.parent,self.root/'output').returncode,0)
  inspect,platform,run=[call['args'] for call in self.calls()]
  self.assertEqual(inspect[-1],'soso-builder:development')
  self.assertIn('linux/arm64',platform)
  self.assertEqual(run[-1],IMAGE_ID)
  self.assertIn('MANUAL_BUILDER_IMAGE_ID='+IMAGE_ID,run)
  self.assertIn('MANUAL_BUILDER_PLATFORM_ID='+PLATFORM_ID,run)
  self.assertNotIn('--platform',run);self.assertIn('--read-only',run);self.assertIn('none',run)
 def test_run_retries_transient_platform_inspect_failure(self):
  self.env['DOCKER_FAIL_PLATFORM_ONCE']='1'
  self.assertEqual(self.run_script('run.sh',HERE.parent,self.root/'output').returncode,0)
  _,first,second,run=[call['args'] for call in self.calls()]
  self.assertEqual(first,second)
  self.assertIn('MANUAL_BUILDER_PLATFORM_ID='+PLATFORM_ID,run)
 def test_run_uses_tagged_platform_if_id_lookup_returns_index(self):
  self.env['DOCKER_ID_INSPECT_RETURNS_INDEX']='1'
  result=self.run_script('run.sh',HERE.parent,self.root/'output')
  self.assertEqual(result.returncode,0,result.stderr)
  _,by_id,by_tag,check_tag,run=[call['args'] for call in self.calls()]
  self.assertEqual(by_id[-1],IMAGE_ID)
  self.assertEqual(by_tag[-1],'soso-builder:development')
  self.assertEqual(check_tag[-1],'soso-builder:development')
  self.assertEqual(run[-1],IMAGE_ID)
  self.assertIn('MANUAL_BUILDER_PLATFORM_ID='+PLATFORM_ID,run)
 def test_run_keeps_index_key_if_tag_moved(self):
  self.env.update(DOCKER_ID_INSPECT_RETURNS_INDEX='1', DOCKER_TAG_MOVED='1')
  result=self.run_script('run.sh',HERE.parent,self.root/'output')
  self.assertEqual(result.returncode,0,result.stderr)
  run=self.calls()[-1]['args']
  self.assertEqual(run[-1],IMAGE_ID)
  self.assertIn('MANUAL_BUILDER_PLATFORM_ID='+IMAGE_ID,run)
 def test_disk_scratch_is_removed_after_success_and_failure(self):
  self.env['SOSO_BUILD_WORK_DISK']='1'
  for fail in (False,True):
   with self.subTest(fail=fail):
    if fail:self.env['DOCKER_FAIL']='compile'
    output=self.root/f'output-{fail}'
    result=self.run_script('run.sh',HERE.parent,output)
    self.assertEqual(result.returncode,7 if fail else 0,result.stderr)
    args=self.calls()[-1]['args']
    scratch=next(arg for arg in args if arg.startswith('type=bind,') and arg.endswith('dst=/work'))
    scratch_path=Path(scratch.split('src=',1)[1].split(',dst=',1)[0])
    self.assertEqual(scratch_path.parent,self.root.resolve())
    self.assertFalse(scratch_path.exists())
    self.assertTrue((output/'build-logs/compile.log').is_file())
 def test_standard_docker_override_passes_through(self):
  self.env['DOCKER_DEFAULT_PLATFORM']='linux/amd64';self.assertEqual(self.run_script('build-image.sh').returncode,0);self.assertEqual(self.run_script('run.sh',HERE.parent,self.root/'output').returncode,0)
  self.assertTrue(all(c['platform']=='linux/amd64' for c in self.calls()))
  self.assertNotIn('--platform',self.calls()[-1]['args'])
  self.assertIn('linux/amd64',self.calls()[-2]['args'])
 def test_explicit_image_and_tag(self):
  self.env['IMAGE_TAG']='custom:test'
  self.assertEqual(self.run_script('build-image.sh').returncode,0)
  self.assertIn('custom:test',self.calls()[0]['args'])
  self.assertEqual(self.run_script('run.sh',HERE.parent,self.root/'output','sha256:chosen').returncode,0)
  self.assertEqual(self.calls()[-3]['args'][-1],'sha256:chosen')
  self.assertEqual(self.calls()[-1]['args'][-1],IMAGE_ID)
 def test_refuses_existing_output(self):
  self.assertEqual(self.run_script('run.sh',HERE.parent,self.root).returncode,2);self.assertFalse(self.log.exists())
 def test_site_build_uses_same_image_and_exports_public_site(self):
  self.env['IMAGE_TAG']='custom:pages'
  result=self.run_script('project-build',self.root/'build')
  self.assertEqual(result.returncode,0,result.stderr)
  calls=self.calls()
  self.assertIn('custom:pages',calls[0]['args'])
  self.assertEqual(calls[2]['args'][-1],'custom:pages')
  self.assertEqual(calls[4]['args'][-1],IMAGE_ID)
  self.assertEqual(calls[5]['args'][-1],'/output/site')
  self.assertEqual(calls[-2]['args'][-4:],[IMAGE_ID,'/scripts/export_site.py','/output/candidates','/output/site'])
  self.assertIn('SOSO_EXPORTER_IMAGE_ID='+PLATFORM_ID,calls[-2]['args'])
  self.assertIn('--read-only',calls[-2]['args'])
  self.assertIn('none',calls[-2]['args'])
  self.assertEqual(calls[-1]['args'][-5:],['soso','verify','--root','/output','--links'])
  self.assertTrue(any(x.endswith('dst=/output,readonly') for x in calls[-1]['args']))
 def test_site_build_refuses_existing_directory_before_docker(self):
  self.assertEqual(self.run_script('project-build',self.root).returncode,2)
  self.assertFalse(self.log.exists())
 def test_repeat_build_removes_previous_output_after_success(self):
  output=self.root/'build'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  self.env['BUILD_TEXT']='rebuilt'
  result=self.run_script('project-build',output)
  self.assertEqual(result.returncode,0,result.stderr)
  self.assertEqual((output/'site/index.html').read_text(),'rebuilt')
  self.assertEqual(json.loads((output/'site-export.json').read_text())['build'],'rebuilt')
  self.assertFalse((output/'.previous').exists())
  self.assertFalse((output/'.next').exists())
  compile_call=self.calls()[-3]['args']
  self.assertTrue(any(arg.endswith('dst=/previous-candidates,readonly') for arg in compile_call))
  export_call=self.calls()[-2]['args']
  self.assertEqual(export_call[-1],'/previous/site')
  self.assertTrue(any(arg.endswith('dst=/previous/site,readonly') for arg in export_call))
  self.assertTrue(any(arg.endswith('dst=/previous/site-export.json,readonly') for arg in export_call))
  self.env['SOSO_REBUILD_ALL']='1'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  self.assertFalse(any('previous-candidates' in arg for arg in self.calls()[-3]['args']))
  self.assertFalse(any('/previous/' in arg for arg in self.calls()[-2]['args']))
 def test_failed_build_preserves_last_good_and_diagnostics(self):
  output=self.root/'build'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  for failure in ['compile','export','verify']:
   self.env['DOCKER_FAIL']=failure
   result=self.run_script('project-build',output)
   self.assertNotEqual(result.returncode,0)
   self.assertEqual((output/'site/index.html').read_text(),'built')
   self.assertEqual(json.loads((output/'site-export.json').read_text())['build'],'built')
   self.assertTrue((output/'.next/candidates/build-logs/compile.log').is_file())
   self.assertFalse((self.repo/'.soso-build.lock').exists())
  del self.env['DOCKER_FAIL']
  self.assertEqual(self.run_script('project-build',output).returncode,0)
 def test_failed_promotion_restores_previous_outputs(self):
  output=self.root/'build'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  (output/'candidates/original').touch()
  self.env['BUILD_TEXT']='replacement'
  stub=self.root/'mv'
  for source in ['build','build/.next']:
   for name in ['candidates','site','site-export.json']:
    with self.subTest(source=source,name=name):
     stub.write_text(f'#!/bin/sh\ncase "$2" in */{source}/{name}) exit 9;; esac\nexec /bin/mv "$@"\n')
     stub.chmod(0o755)
     result=self.run_script('project-build',output)
     self.assertEqual(result.returncode,9,result.stderr)
     self.assertTrue((output/'candidates/original').exists())
     self.assertEqual((output/'site/index.html').read_text(),'built')
     self.assertEqual(json.loads((output/'site-export.json').read_text())['build'],'built')
     self.assertFalse((output/'.previous').exists())
  stub.unlink()
  self.assertEqual(self.run_script('project-build',output).returncode,0)
 def test_failed_rollback_preserves_backup_and_blocks_rebuild(self):
  output=self.root/'build'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  stub=self.root/'mv'
  stub.write_text('#!/bin/sh\ncase "$2" in */.next/site|*/.previous/site) exit 9;; esac\nexec /bin/mv "$@"\n')
  stub.chmod(0o755)
  self.assertEqual(self.run_script('project-build',output).returncode,2)
  stub.unlink()
  self.assertEqual(self.run_script('project-build',output).returncode,2)
  self.assertEqual((output/'.previous/site/index.html').read_text(),'built')
 def test_symlink_and_live_lock_refused(self):
  output=self.root/'build'
  self.assertEqual(self.run_script('project-build',output).returncode,0)
  link=self.root/'link'; link.symlink_to(output)
  self.assertEqual(self.run_script('project-build',str(link)+'/').returncode,2)
  (self.repo/'.soso-build.lock').mkdir()
  self.assertEqual(self.run_script('project-build',output).returncode,2)
  (self.repo/'.soso-build.lock').rmdir()
  outside=self.root/'protected'; outside.mkdir()
  (outside/'source').write_text('preserve')
  (output/'.next').symlink_to(outside)
  self.assertEqual(self.run_script('project-build',output).returncode,2)
  self.assertEqual((outside/'source').read_text(),'preserve')
 def test_output_dir_symlink_is_never_adopted(self):
  output=self.root/'output'
  target=self.root/'missing'
  output.symlink_to(target)
  self.assertEqual(self.run_script('run.sh',HERE.parent,output).returncode,2)
  self.assertFalse(target.exists())
  self.assertFalse(self.log.exists())
 def test_disk_reporting_is_informational(self):
  result=self.run_script('project-build',self.root/'out')
  self.assertEqual(result.returncode,0,result.stderr)
  self.assertIn('Free space',result.stderr)
 def test_invalid_mode_never_calls_docker(self):
  self.assertEqual(self.run_script('build-image.sh','wrong').returncode,2);self.assertFalse(self.log.exists())
if __name__=='__main__':unittest.main()
