import concurrent.futures, copy, json, os, sqlite3, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=tempfile.TemporaryDirectory()
os.environ['STORY_HOME']=ROOT.name
import factory as f
import ideas, publish, metrics, intake
from render import FF,check,run

class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.db=f.connect()
        self.db.execute('delete from jobs')
        self.specs=f.catalogue()
        (f.DATA/'pause').unlink(missing_ok=True)
    def tearDown(self):
        self.db.close()

    def test_limit_with_threads(self):
        def fill(_):
            db=f.connect()
            result=f.plan(db)
            db.close()
            return result
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(len(x) for x in pool.map(fill,range(8))),1)
        row=self.db.execute('select id,spec from jobs').fetchone()
        self.assertEqual(json.loads(row['spec'])['language'],'pl')
        self.assertEqual(f.plan(self.db,10),[])
        with patch.object(f,'DATE',return_value='2040-01-01'):
            self.assertEqual(f.plan(self.db,10),[])  # unreviewed pilot cannot spawn a new batch

    def test_archived_english_cannot_plan(self):
        old=next(x for x in self.specs if x.get('language','en')=='en')
        self.assertEqual(f.plan(self.db,10,[old]),[])

    def test_missing_voice_cannot_plan(self):
        pl=next(x for x in self.specs if x.get('language')=='pl')
        missing=dict(pl,id='pl-missing',master='no-such-voice.m4a')
        self.assertEqual(f.plan(self.db,1,[missing]),[])

    def test_recover_and_pause(self):
        f.plan(self.db,1)
        f.claim(self.db)
        (f.DATA/'pause').touch()
        f.worker(self.db)
        pl=next(j for j in f.snapshot(self.db)['jobs'] if j['language']=='pl')
        self.assertEqual(pl['state'],'queued')
        (f.DATA/'pause').unlink()
        with patch.object(f,'pack',return_value=dict(technical_qc='pass')):
            f.worker(self.db)
        self.assertEqual(self.db.execute('select state,tries from jobs').fetchone()[:],('draft',2))
        pl=next(j for j in f.snapshot(self.db)['jobs'] if j['language']=='pl')
        self.assertEqual(pl['state'],'missing')

    def test_script_guard(self):
        for key,bad in [('id','../../test'),('voice','rms,foo'),('master','../42.m4a'),('cuts',[[4,30],[2,9]])]:
            with self.assertRaises(ValueError):f.validate(dict(self.specs[0],**{key:bad}))

    def test_local_scenes(self):
        story=dict(language='pl',title="Peron zaginął w nocy",caption="Co było na peronie?",shots=[
            dict(scene=scene,words="Na peronie pojawił się numer "+str(i)+".") for i,scene in enumerate([2,3,6,9,13,16,24,27])])
        self.assertTrue(ideas.make(story,[])['id'].startswith('auto-'))
        with self.assertRaises(ValueError):ideas.make(dict(story,language='en'),[])
        with self.assertRaises(ValueError):ideas.make(story,[ideas.make(story,[])])

    def test_black_silent_film(self):
        file=f.DATA/'bad.mp4'
        run(FF+['-f','lavfi','-i','color=c=black:s=720x1280:r=30:d=2','-f','lavfi','-i','anullsrc=r=48000:cl=mono:d=2',
                '-c:v','libx264','-preset','ultrafast','-c:a','aac',file])
        with self.assertRaises(ValueError):check(file,2)
        file.write_bytes(b'broken')
        with self.assertRaises(subprocess.CalledProcessError):check(file,2)

    def test_metrics_and_batch(self):
        row=dict(id='floor-42',platform='youtube',age_hours='24',views='1000',average_seconds='36',new_followers='7')
        self.assertEqual(metrics.report([row])[0]['watch_pct'],50)
        self.assertEqual(metrics.report([row])[0]['new_per_1000'],7)
        story=dict(language='pl',title="Peron zniknął",caption="Co się stało?",shots=[
            dict(scene=scene,words="Na peronie pojawił się numer "+str(i)+".") for i,scene in enumerate([2,3,6,9,13,16,24,27])])
        result=intake.import_batch(self.db,[story])
        self.assertEqual(result['added'],[])
        self.assertTrue(result['rejected'])  # no Polish audio supplied
        self.assertEqual(intake.import_batch(self.db,[dict(story,language='en')])['added'],[])

    def test_delivery_guard(self):
        with self.assertRaises(ValueError):publish.ticket_for(self.db,'floor-42','youtube')
        f.plan(self.db,1)
        self.db.execute("update jobs set state='ready',qc=?", (json.dumps({'technical_qc':'pass'}),))
        ident=self.db.execute('select id from jobs').fetchone()[0]
        with self.assertRaisesRegex(ValueError,'akceptacja'):publish.ticket_for(self.db,ident,'youtube')
        basic=dict(id='episode',sha256='123',platform='youtube',privacy='private',approved=False,account='test',
            madeForKids=False,synthetic=True,title='Title',description='My story',publishAt=None)
        with self.assertRaises(ValueError):publish.verify(basic,basic)
        with self.assertRaises(ValueError):publish.verify(dict(basic,approved=True,sha256='other'),basic)
        publish.verify(dict(basic,approved=True),basic)

    def test_fake_requests(self):
        f1=f.DATA/'example'
        f1.write_bytes(b'fixture')
        with patch.object(publish,'send',side_effect=[(200,{'Location':'https://www.googleapis.com/x'},b''),
                  (201,{},b'{"id":"test"}')]) as fake:
            ref=publish.youtube(f1,dict(title='t',description='d',synthetic=True,madeForKids=False,privacy='private'),'fixture')
            self.assertEqual(ref,'test')
            self.assertEqual(fake.call_count,2)
        with patch.object(publish,'send',side_effect=[(200,{},b'{"error":{"code":"ok"},"data":{"upload_url":"https://open-upload.tiktokapis.com/x","publish_id":"ref"}}'),(201,{},b'')]) as fake:
            self.assertEqual(publish.tiktok(f1,{},'fixture'),'ref')
            self.assertEqual(fake.call_args.args[2]['Content-Range'],'bytes 0-6/7')
if __name__=='__main__':unittest.main(verbosity=2)

