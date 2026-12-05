"""Presentation semantics, evidence freshness, per-clip accounting and entrypoint guards.

Opaque fixture bytes exercise record/hash checks, not optical/video judgement.
"""
import argparse,copy,hashlib,importlib.util,json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch

SKILL=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SKILL/'scripts'))
import presentation_policy as policy
import manage


def clip(style='doodle',total=212,animated=71,purpose='template_demo'):
    box={'x':0,'y':0,'width':1080,'height':1920}
    segments=[]
    if animated:segments.append({'id':style+'-motion','from':0,'duration':animated,'lead':'style_animation','layout':'dominant_stage','asset_ids':[],'primary_stage':box.copy(),
                                 'animationEvidence':{'category':'primary_animation','component':f'src/styles/{style}.tsx','motion':'draw paths and move authored objects'}})
    if animated<total:segments.append({'id':style+'-presenter','from':animated,'duration':total-animated,'lead':'presenter','layout':'full_screen','asset_ids':[],'primary_stage':box.copy()})
    return {'clip_id':style+'-A','style_id':style,'variant':'A','purpose':purpose,'total_frames':total,'fps':25,'canvas':{'width':1080,'height':1920},'customer_assets':[],'segments':segments}


def document(value):return {'version':1,**copy.deepcopy(value)}


class PolicyTests(unittest.TestCase):
    def setUp(self):self.temp=tempfile.TemporaryDirectory(prefix='呈现策略-');self.project=Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def check(self,value,phase='planning',expected=None):return policy.validate_policy(document(value),self.project,phase,expected)
    def file(self,name,data):
        path=self.project/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        return {'path':name,'sha256':hashlib.sha256(data).hexdigest()}
    def reviewed(self,value,render=None):
        value=copy.deepcopy(value);render=render or self.file(f'proof/{value["style_id"]}.mp4',b'render:'+value['style_id'].encode())
        fingerprint=policy.planning_fingerprint(value)
        def review(checks):return {'status':'passed','reviewer':'fixture visual reviewer','notes':'Test record only; no optical judgement performed by validator.','render_sha256':render['sha256'],'planning_sha256':fingerprint,'checks':{k:True for k in checks}}
        value['proof']={'render':render,'visual_review':review(['current_render_verified'])}
        for segment in value['segments']:
            if segment.get('animationEvidence',{}).get('category')=='primary_animation':
                frames=[]
                for offset in [0,segment['duration']-1]:
                    item=self.file(f'proof/{value["style_id"]}-{offset}.png',b'frame:'+value['style_id'].encode()+str(offset).encode())
                    frames.append({**item,'frame':segment['from']+offset,'render_sha256':render['sha256']})
                segment['animationEvidence']['preview_frames']=frames
                segment['proof']={'visual_review':review(['primary_animation','motion_visible'])}
        return value

    def test_ceil_is_per_frame_not_seconds_or_area(self):
        for total,expected in [(212,71),(250,84),(1,1),(2,1),(4,2)]:
            c=clip(total=total,animated=expected);c['fps']=29.97
            result=self.check(c)
            self.assertTrue(result['planning']['pass']);self.assertEqual(result['clips'][0]['animation']['required_frames'],expected)
            if expected>1:self.assertFalse(self.check(clip(total=total,animated=expected-1))['planning']['pass'])

    def test_supporting_caption_transition_static_do_not_count(self):
        for category,layout in [('supporting','supporting'),('caption','full_screen'),('transition','full_screen'),('static','full_screen')]:
            c=clip(animated=212);c['segments'][0]['layout']=layout;c['segments'][0]['animationEvidence']['category']=category
            r=self.check(c);self.assertFalse(r['planning']['pass']);self.assertEqual(r['clips'][0]['animation']['declared_unique_primary_frames'],0)

    def test_overlap_union_does_not_double_count(self):
        c=clip(animated=50);first=c['segments'][0];second=copy.deepcopy(first);second.update(id='second',**{'from':30,'duration':40})
        c['segments']=[first,second,{**c['segments'][1],'from':70,'duration':142}]
        r=self.check(c);self.assertFalse(r['planning']['pass']);self.assertEqual(r['clips'][0]['animation']['declared_unique_primary_frames'],70)
        self.assertEqual(r['clips'][0]['animation']['union_intervals'],[[0,70]])

    def test_conflicting_primary_overlap_is_rejected(self):
        c=clip();c['segments'][1]['from']=70;c['segments'][1]['duration']=142
        self.assertIn('Conflicting primary',json.dumps(self.check(c)))

    def test_final_video_has_no_demo_quota(self):
        c=clip(animated=0,purpose='final_video');r=self.check(c)
        self.assertTrue(r['planning']['pass']);self.assertEqual(r['status'],'pass_planning');self.assertFalse(r['all_pass']);self.assertFalse(r['actual_qa_pass'])
        c['purpose']='template_demo';self.assertFalse(self.check(c)['planning']['pass'])

    def test_customer_photo_needs_its_own_fullscreen_primary(self):
        c=clip(animated=0,purpose='final_video');c['customer_assets']=[{'id':'photo','required_exposure':'full_screen_primary','focal_subject':'whole food subject','source_refs':[{'path':'public/photo.jpg'}]}]
        c['segments'][0].update(lead='customer_asset',layout='supporting',asset_ids=['photo'],asset_presentation='whole_image')
        self.assertFalse(self.check(c)['planning']['pass'])
        c['segments'][0]['layout']='full_screen';c['segments'][0]['asset_presentation']='background_only';self.assertFalse(self.check(c)['planning']['pass'])
        c['segments'][0]['asset_presentation']='whole_image';self.assertTrue(self.check(c)['planning']['pass'])
        c['segments'][0]['primary_stage']['width']=350;self.assertFalse(self.check(c)['planning']['pass'])

    def test_customer_exception_must_cite_explicit_user_instruction(self):
        c=clip(animated=0,purpose='final_video');c['customer_assets']=[{'id':'photo','required_exposure':'full_screen_primary','focal_subject':'food','source_refs':[{'path':'public/a.jpg'}],'exception':{'authorized_by':'agent','reason':'looks nicer'}}]
        self.assertFalse(self.check(c)['planning']['pass'])
        c['customer_assets'][0]['exception']={'authorized_by':'user','instruction_ref':'chat/user-message-17','quote':'Keep this specific photo in the corner.','reason':'Explicit requested reproduction.'}
        r=self.check(c);self.assertTrue(r['planning']['pass']);self.assertIsNotNone(r['clips'][0]['customer_asset_exposure']['photo']['explicit_exception'])

    def test_ten_clips_one_pass_never_batch_passes(self):
        clips=[clip('style'+str(i),animated=71 if i==0 else 70) for i in range(10)]
        r=policy.validate_policy({'version':1,'purpose':'template_demo','clips':clips},self.project,'planning',[(c['style_id'],'A') for c in clips])
        self.assertFalse(r['planning']['pass']);self.assertEqual(sum(c['planning']['pass'] for c in r['clips']),1)
        missing=policy.validate_policy({'version':1,'clips':[clips[0]]},self.project,'planning',[(c['style_id'],'A') for c in clips])
        self.assertEqual(len(missing['missing_clips']),9);self.assertFalse(missing['planning']['pass'])

    def test_each_clip_uses_its_own_total_duration(self):
        c1=clip('first',212,71);c2=clip('second',250,83)
        r=policy.validate_policy({'version':1,'clips':[c1,c2]},self.project)
        self.assertEqual([c['animation']['required_frames'] for c in r['clips']],[71,84]);self.assertFalse(r['planning']['pass'])

    def test_copying_whole_plan_under_other_style_ids_is_rejected(self):
        one=clip('one');two=copy.deepcopy(one);two.update(clip_id='two-A',style_id='two');two['segments'][0]['id']='renamed-motion'
        r=policy.validate_policy({'version':1,'clips':[one,two]},self.project)
        self.assertFalse(r['planning']['pass']);self.assertIn('same entire presentation plan',str(r))

    def test_missing_actual_evidence_is_pending_not_pass(self):
        r=self.check(clip(),'rendered');self.assertTrue(r['planning']['pass']);self.assertEqual(r['status'],'pending_evidence');self.assertFalse(r['all_pass'])

    def test_recorded_review_is_hash_bound_and_not_optical_approval(self):
        c=self.reviewed(clip());r=self.check(c,'rendered')
        self.assertTrue(r['all_pass']);self.assertEqual(r['status'],'recorded_review_pass');self.assertFalse(r['automatic_visual_judgement'])
        (self.project/c['proof']['render']['path']).write_bytes(b'changed render')
        self.assertFalse(self.check(c,'rendered')['all_pass'])

    def test_changed_plan_invalidates_recorded_visual_review(self):
        c=self.reviewed(clip());c['segments'][0]['animationEvidence']['motion']='a new movement after review'
        r=self.check(c,'rendered');self.assertFalse(r['all_pass']);self.assertIn('planning SHA256',str(r))

    def test_same_motion_frame_or_shared_render_cannot_certify_many_clips(self):
        c=self.reviewed(clip());c['segments'][0]['animationEvidence']['preview_frames'][1]=copy.deepcopy(c['segments'][0]['animationEvidence']['preview_frames'][0])
        self.assertFalse(self.check(c,'rendered')['all_pass'])
        render=self.file('shared.mp4',b'shared');one=self.reviewed(clip('one'),render);two=self.reviewed(clip('two'),render)
        r=policy.validate_policy({'version':1,'clips':[one,two]},self.project,'rendered');self.assertFalse(r['all_pass']);self.assertIn('reuse the same rendered-video proof',str(r))

    def test_nonportable_or_missing_source_evidence_is_not_passed(self):
        c=self.reviewed(clip());c['proof']['render']['path']='C:/old-computer/video.mp4'
        self.assertFalse(self.check(c,'rendered')['all_pass'])

    def test_historical_is_explicitly_legacy_not_current_pass(self):
        r=self.check(clip(animated=0,purpose='historical_reproduction'),'rendered')
        self.assertEqual(r['status'],'legacy_only');self.assertFalse(r['all_pass']);self.assertFalse(r['new_policy_compliant']);self.assertTrue(policy.execution_allowed(r,'rendered'))

    def test_absent_legacy_policy_does_not_become_new_compliant(self):
        r=policy.check_project(self.project);self.assertEqual(r['status'],'historical_not_checked');self.assertFalse(r['all_pass'])
        (self.project/'.skill-project.json').write_text(json.dumps({'presentationPolicyRequired':True,'mode':'new'}))
        self.assertEqual(policy.check_project(self.project)['status'],'fail')

    def test_rendered_proof_must_match_this_output_directory(self):
        c=self.reviewed(clip());(self.project/'content').mkdir();(self.project/'content/presentation-policy.json').write_text(json.dumps(document(c)))
        out=self.project/'out';out.mkdir()
        result=policy.check_project(self.project,'rendered',expected_styles=['doodle'],render_directory=out)
        self.assertFalse(result['all_pass']);self.assertEqual(result['render_sha_missing_from_output'],['doodle-A'])
        shutil.copyfile(self.project/c['proof']['render']['path'],out/'current.mp4')
        self.assertTrue(policy.check_project(self.project,'rendered',expected_styles=['doodle'],render_directory=out)['all_pass'])

    def test_variant_requires_its_own_clip_policy(self):
        (self.project/'content').mkdir();(self.project/'content/presentation-policy.json').write_text(json.dumps(document(clip())))
        result=policy.check_project(self.project,variant='B',expected_styles=['doodle'])
        self.assertFalse(result['planning']['pass']);self.assertEqual(result['missing_clips'],[['doodle','B']])

    def test_new_project_cannot_silently_switch_to_legacy_purpose(self):
        (self.project/'content').mkdir();(self.project/'content/presentation-policy.json').write_text(json.dumps(document(clip(animated=0,purpose='historical_reproduction'))))
        (self.project/'.skill-project.json').write_text(json.dumps({'mode':'new','presentationPolicyRequired':True}))
        result=policy.check_project(self.project,expected_styles=['doodle'])
        self.assertEqual(result['status'],'fail');self.assertFalse(policy.execution_allowed(result,'planning'))

    def test_invalid_input_fails_cleanly(self):
        self.assertEqual(policy.validate_policy([],self.project)['status'],'fail')
        for key,value in [('total_frames',3.5),('fps',0),('canvas',None),('segments',[])]:
            c=clip();c[key]=value;self.assertFalse(self.check(c)['planning']['pass'])


class InitIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='Skill-入口-');self.base=Path(self.temp.name);self.template=self.base/'fixture-template';self.template.mkdir()
        for name in ['scripts','styles','content','tests']:(self.template/name).mkdir()
        (self.template/'package.json').write_text(json.dumps({'name':'policy-test','scripts':{'plan':'node scripts/plan.mjs','render':'node scripts/render.mjs','verify':'python scripts/verify.py','baseline:freeze':'node scripts/freeze_baseline.mjs'}}))
        (self.template/'styles/manifest.json').write_text(json.dumps([{'id':'doodle'}]))
        (self.template/'content/hotpot.json').write_text(json.dumps({'id':'fixture-digital-human-v4','sourceHash':'a'*64,'treatment_id':'template-demo-v4','purpose':'template_demo','durationInFrames':212,'durationMs':8480,'fps':25,'width':1080,'height':1920}))
        (self.template/'scripts/catalog.mjs').write_text("export const CATALOG=[{id:'doodle'}];export const resolveStyle=s=>{if(s!=='doodle')throw new Error('unknown');return CATALOG[0]};")
        for name in ['plan.mjs','render.mjs','freeze_baseline.mjs']:(self.template/'scripts'/name).write_text("import fs from 'node:fs';fs.writeFileSync('EXECUTED-'+"+json.dumps(name)+",'yes');")
        (self.template/'scripts/verify.py').write_text('"""Fixture."""\nfrom __future__ import annotations\nfrom pathlib import Path\nPath("EXECUTED-verify").write_text("yes")\n')
        fixture=PolicyTests();fixture.project=self.template
        current=fixture.reviewed(clip(animated=84));pending=copy.deepcopy(clip(animated=84));pending.update(clip_id='doodle-B',variant='B');pending['proof']={}
        (self.template/'content/presentation-policy.json').write_text(json.dumps({'version':1,'purpose':'template_demo','clips':[current,pending]}))
        (self.template/'styles/baseline-lock.json').write_text(json.dumps({'schemaVersion':5,'treatmentId':'template-demo-v4','styles':[{'id':'doodle','reference':{'file':current['proof']['render']['path'],'sha256':current['proof']['render']['sha256']}}]}))

    def tearDown(self):self.temp.cleanup()
    def initialize(self,mode='new',purpose='template_demo'):
        target=self.base/('工作项目-'+mode)
        with patch.object(manage,'TEMPLATE',self.template):manage.init(argparse.Namespace(project=target,offline=False,mode=mode,purpose=purpose))
        return target

    def test_parser_defaults_to_new_final_video(self):
        with patch.object(sys,'argv',['manage.py','init','--project',str(self.base/'unused')]),patch.object(manage,'init') as mocked:
            manage.main();args=mocked.call_args.args[0];self.assertEqual(args.mode,'new');self.assertEqual(args.purpose,'final_video')

    def test_new_init_pending_and_direct_entries_block_before_execution(self):
        target=self.initialize();self.assertEqual(json.loads((target/'content/presentation-policy.json').read_text())['clips'],[])
        self.assertTrue(json.loads((target/'.skill-project.json').read_text())['presentationPolicyRequired'])
        binary=manage.private_node()
        if not binary:self.skipTest('Node unavailable for entrypoint integration')
        for name in ['plan.mjs','render.mjs','freeze_baseline.mjs']:
            result=subprocess.run([binary,str(target/'scripts'/name),'--style','doodle'],cwd=target,capture_output=True,text=True,encoding='utf-8',errors='replace')
            self.assertNotEqual(result.returncode,0);self.assertFalse((target/('EXECUTED-'+name)).exists());self.assertIn('Presentation policy',result.stderr)
        result=subprocess.run([sys.executable,str(target/'scripts/verify.py'),'--style','doodle'],cwd=target,capture_output=True,text=True,encoding='utf-8',errors='replace')
        self.assertNotEqual(result.returncode,0);self.assertFalse((target/'EXECUTED-verify').exists())

    def test_npm_cannot_bypass_pending_guard(self):
        target=self.initialize();native=manage.native_npm_command(target)
        if not native:self.skipTest('Host-native Node/npm unavailable; foreign Windows wrappers in Unix PATH are not usable npm')
        command=[*native,'run','plan','--','--style','doodle']
        result=subprocess.run(command,cwd=target,env=manage.environment(target),capture_output=True,text=True,encoding='utf-8',errors='replace')
        self.assertNotEqual(result.returncode,0);self.assertFalse((target/'EXECUTED-plan.mjs').exists());self.assertIn('Presentation policy',result.stderr)

    def test_unix_rejects_windows_node_without_executing_it(self):
        foreign=self.base/'node.exe';foreign.write_bytes(b'MZfixture')
        with patch.object(manage.platform,'system',return_value='Linux'),patch.object(manage.subprocess,'run') as run:
            self.assertFalse(manage.is_native_node(str(foreign)));run.assert_not_called()

    def test_node_platform_probe_must_match_actual_host(self):
        candidate=self.base/'node';candidate.write_bytes(b'fixture native-looking executable')
        result=subprocess.CompletedProcess([],0,stdout='win32\n',stderr='')
        with patch.object(manage.platform,'system',return_value='Linux'),patch.object(manage.subprocess,'run',return_value=result):
            self.assertFalse(manage.is_native_node(str(candidate)))

    def test_npm_cannot_use_windows_path_without_native_node(self):
        with patch.object(manage,'private_node',return_value=None),patch.object(manage,'execute') as execute:
            self.assertIsNone(manage.native_npm_command(self.base))
            with self.assertRaisesRegex(RuntimeError,'Host-native Node/npm'):manage.npm(self.base,'ci')
            execute.assert_not_called()

    def test_help_exits_before_custom_plan_render_or_freeze_can_execute(self):
        target=self.initialize();binary=manage.private_node()
        if not binary:self.skipTest('Node unavailable')
        for name in ['plan.mjs','render.mjs','freeze_baseline.mjs']:
            result=subprocess.run([binary,str(target/'scripts'/name),'--help'],cwd=target,capture_output=True,text=True,encoding='utf-8',errors='replace')
            self.assertEqual(result.returncode,0);self.assertIn('No plan/render/freeze action was executed',result.stdout)
            self.assertFalse((target/('EXECUTED-'+name)).exists())

    def test_baseline_preserves_current_policy_proof_and_frozen_bytes(self):
        before={p.relative_to(self.template).as_posix():p.read_bytes() for p in self.template.rglob('*') if p.is_file()};target=self.initialize('baseline')
        for name,contents in before.items():self.assertEqual((target/name).read_bytes(),contents)
        marker=json.loads((target/'.skill-project.json').read_text())
        self.assertEqual(marker['baselineContentId'],'fixture-digital-human-v4');self.assertEqual(marker['baseline']['purpose'],'template_demo');self.assertEqual(marker['skillVersion'],'1.3.0')
        a=policy.check_project(target,'rendered',expected_styles=['doodle'],variant='A');b=policy.check_project(target,'rendered',expected_styles=['doodle'],variant='B')
        self.assertEqual(a['status'],'recorded_review_pass');self.assertTrue(a['all_pass']);self.assertEqual(b['status'],'pending_evidence');self.assertFalse(b['all_pass'])
        self.assertFalse((target/'scripts/presentation_guard.mjs').exists())

    def test_new_guard_uses_current_marker_identity_not_hotpot_constant(self):
        target=self.initialize()
        with self.assertRaisesRegex(RuntimeError,'fixture-digital-human-v4'):manage.guard_new_content(target)
        content=json.loads((target/'content/hotpot.json').read_text());content['id']='actual-new-user-source';(target/'content/hotpot.json').write_text(json.dumps(content))
        manage.guard_new_content(target)

    def test_guard_injection_is_byte_idempotent(self):
        target=self.initialize();before={p.relative_to(target).as_posix():p.read_bytes() for p in target.rglob('*') if p.is_file()}
        manage.inject_presentation_guards(target);manage.inject_presentation_guards(target)
        for name,contents in before.items():self.assertEqual((target/name).read_bytes(),contents)
        source=(target/'scripts/verify.py').read_text();self.assertEqual(source.count("_presentation_guard('planning')"),1)
        binary=manage.private_node()
        if binary:
            for file in ['plan.mjs','render.mjs','freeze_baseline.mjs']:
                result=subprocess.run([binary,'--check',str(target/'scripts'/file)],capture_output=True)
                self.assertEqual(result.returncode,0,result.stderr)

    def test_pre_guarded_template_and_old_double_prefix_repair(self):
        manage.inject_presentation_guards(self.template)
        for name in ['plan.mjs','render.mjs','freeze_baseline.mjs']:
            path=self.template/'scripts'/name;source=path.read_text();prefix=source[:source.index("import fs from 'node:fs'")];path.write_text(prefix+source)
        path=self.template/'scripts/verify.py';source=path.read_text();start=source.index('import sys as _presentation_sys');end=source.index("_presentation_guard('planning')")+len("_presentation_guard('planning')")
        path.write_text(source[:start]+source[start:end]+'\n'+source[start:])
        target=self.initialize();manage.inject_presentation_guards(target)
        self.assertEqual((target/'scripts/verify.py').read_text().count("_presentation_guard('planning')"),1)
        binary=manage.private_node()
        for name in ['plan.mjs','render.mjs','freeze_baseline.mjs']:
            source=(target/'scripts'/name).read_text();self.assertEqual(source.count('import {assertPresentationPolicy'),1)
            if binary:
                result=subprocess.run([binary,str(target/'scripts'/name),'--help'],cwd=target,capture_output=True,text=True,encoding='utf-8',errors='replace')
                self.assertEqual(result.returncode,0,result.stderr);self.assertFalse((target/('EXECUTED-'+name)).exists())

    def test_baseline_info_is_derived_from_active_files(self):
        info=manage.baseline_info(self.template)
        self.assertEqual(info['contentId'],'fixture-digital-human-v4');self.assertEqual(info['durationFrames'],212);self.assertEqual(info['purpose'],'template_demo');self.assertEqual(len(info['referenceVideos']),1)
        self.assertEqual(info['policySha256'],manage.digest(self.template/'content/presentation-policy.json'))

    def test_actual_catalog_all_does_not_accept_a_single_clip(self):
        binary=manage.private_node()
        if not binary:self.skipTest('Node unavailable')
        styles=policy.catalog_styles(manage.TEMPLATE,'all',binary)
        self.assertEqual(len(styles),10)
        r=policy.validate_policy(document(clip()),self.base,'planning',[(s,'A') for s in styles])
        self.assertFalse(r['planning']['pass']);self.assertEqual(len(r['missing_clips']),9)


if __name__=='__main__':unittest.main()
